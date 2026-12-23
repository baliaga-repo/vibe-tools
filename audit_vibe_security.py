# -*- coding: utf-8 -*-
"""
[ID]: Skrip Audit Keamanan & Integritas Konfigurasi Universal (gaya AgentShield)
untuk repositori `vibe_tools` atau repositori kustomisasi agent lainnya.
Memeriksa kebocoran token/API key, berkas sensitif, path lokal privat,
validitas berkas JSON (hooks/MCP), dan integritas YAML frontmatter pada `rules/*.md`.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

DIR_DIABAIKAN = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}
BATAS_UKURAN_SCAN_BYTE = 1024 * 1024  # 1 MB

NAMA_FILE_SENSITIF = {
    ".env",
    "openrouter_api_key.txt",
    "openrouter_key.txt",
    "id_rsa",
    "id_ed25519",
    "credentials.json",
    "secret.json",
    "cookies.txt",
}
EKSTENSI_SENSITIF = (".pem", ".key", ".p12", ".pfx")

POLA_RAHASIA: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"sk-or-v1-[0-9a-zA-Z]{32,}"), "OpenRouter API Key"),
    (re.compile(r"sk-(?:proj-|ant-)?[0-9a-zA-Z_-]{32,}"), "OpenAI / Anthropic API Key"),
    (re.compile(r"ghp_[0-9a-zA-Z]{36,}"), "GitHub Personal Access Token"),
    (re.compile(r"github_pat_[0-9a-zA-Z_]{60,}"), "GitHub Fine-Grained Token"),
    (re.compile(r"AIzaSy[0-9a-zA-Z_-]{30,}"), "Google API Key"),
    (re.compile(r"AKIA[0-9A-Z]{16}"), "AWS Access Key ID"),
    (re.compile(r"xox[baprs]-[0-9a-zA-Z-]{10,}"), "Slack Token"),
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"), "Private Key Material"),
]

# Deteksi path lokal Windows dengan nama user nyata atau Google Drive pribadi
POLA_USER_WIN = re.compile(r"(?i)[A-Z]:\\Users\\([A-Za-z0-9._-]+)\\")
POLA_MY_DRIVE = re.compile(r"(?i)[A-Z]:\\My Drive\\")
PLACEHOLDER_USER = {
    "user",
    "username",
    "yourname",
    "your_username",
    "nama",
    "nama_user",
    "admin",
    "example",
    "public",
    "default",
}
POLA_GLOBS_LIST = re.compile(r"^\s*globs\s*:\s*\[", re.MULTILINE)


@dataclass
class TemuanAudit:
    """[ID]: Representasi satu temuan audit keamanan atau integritas konfigurasi."""

    file_rel: str
    tingkat: str  # "BLOCK" atau "WARN"
    kategori: str
    detail: str


def _adalah_placeholder(teks: str) -> bool:
    """[ID]: Mengecek apakah nilai yang tertangkap hanyalah contoh/placeholder."""
    low = teks.lower()
    return any(k in low for k in ("xxxx", "tempel", "placeholder", "example", "your_", "..."))


def _cek_frontmatter_rule(teks: str, file_rel: str) -> list[TemuanAudit]:
    """[ID]: Memvalidasi YAML frontmatter pada file `rules/*.md` agar sesuai aturan Antigravity."""
    temuan: list[TemuanAudit] = []
    lines = teks.splitlines()
    if not lines or lines[0].strip() != "---":
        temuan.append(
            TemuanAudit(
                file_rel,
                "BLOCK",
                "YAML Frontmatter",
                "Baris pertama rule `.md` wajib dimulai dengan `---`.",
            )
        )
        return temuan

    end_idx = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if end_idx is None:
        temuan.append(
            TemuanAudit(
                file_rel,
                "BLOCK",
                "YAML Frontmatter",
                "Blok frontmatter `---` tidak memiliki penutup.",
            )
        )
        return temuan

    fm_block = "\n".join(lines[1:end_idx])
    if POLA_GLOBS_LIST.search(fm_block):
        temuan.append(
            TemuanAudit(
                file_rel,
                "BLOCK",
                "YAML Frontmatter",
                "`globs` tidak boleh berupa YAML list `[...]`; gunakan string skalar.",
            )
        )
    return temuan


def audit_satu_berkas(path: Path, repo_dir: Path) -> list[TemuanAudit]:
    """[ID]: Menjalankan seluruh pemeriksaan keamanan dan integritas pada satu berkas."""
    temuan: list[TemuanAudit] = []
    if not path.is_file():
        return temuan

    try:
        file_rel = str(path.resolve().relative_to(repo_dir.resolve())).replace("\\", "/")
    except ValueError:
        file_rel = path.name

    nama_low = path.name.lower()
    if (
        nama_low in NAMA_FILE_SENSITIF
        or (nama_low.startswith(".env.") and nama_low not in (".env.example", ".env.template"))
        or nama_low.endswith(EKSTENSI_SENSITIF)
    ):
        temuan.append(TemuanAudit(file_rel, "BLOCK", "Berkas Sensitif", path.name))
        return temuan

    try:
        if path.stat().st_size > BATAS_UKURAN_SCAN_BYTE:
            return temuan
        teks = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return temuan

    # 1. Validasi JSON untuk berkas konfigurasi (.json)
    if nama_low.endswith(".json"):
        try:
            json.loads(teks)
        except json.JSONDecodeError as exc:
            temuan.append(
                TemuanAudit(
                    file_rel,
                    "BLOCK",
                    "JSON Tidak Valid",
                    f"Baris {exc.lineno}: {exc.msg}",
                )
            )

    # 2. Validasi YAML Frontmatter untuk berkas rules/*.md
    bagian_path = Path(file_rel).parts
    if len(bagian_path) >= 2 and bagian_path[0] == "rules" and nama_low.endswith(".md"):
        temuan.extend(_cek_frontmatter_rule(teks, file_rel))

    # Hindari false-positive saat memindai definisi pola di skrip audit ini sendiri
    if path.resolve() == Path(__file__).resolve():
        return temuan

    # 3. Deteksi kebocoran token / secret
    for pola, label in POLA_RAHASIA:
        for cocok in pola.findall(teks):
            if not _adalah_placeholder(cocok):
                cuplikan = f"{cocok[:10]}...{cocok[-4:]}" if len(cocok) > 16 else "***"
                temuan.append(TemuanAudit(file_rel, "BLOCK", f"Token {label}", cuplikan))

    # 4. Deteksi path lokal pribadi (peringatan privasi)
    for match in POLA_USER_WIN.finditer(teks):
        user_seg = match.group(1)
        if user_seg.lower() not in PLACEHOLDER_USER:
            temuan.append(
                TemuanAudit(file_rel, "WARN", "Path Lokal User", f"C:\\Users\\{user_seg}\\...")
            )
            break

    if POLA_MY_DRIVE.search(teks):
        temuan.append(
            TemuanAudit(file_rel, "WARN", "Path Lokal Drive", "Terdeteksi path `My Drive` lokal.")
        )

    return temuan


def audit_daftar_berkas(daftar_path: list[Path], repo_dir: Path) -> list[TemuanAudit]:
    """[ID]: Mengaudit daftar berkas tertentu terhadap seluruh aturan keamanan."""
    hasil: list[TemuanAudit] = []
    for p in daftar_path:
        hasil.extend(audit_satu_berkas(p, repo_dir))
    return hasil


def audit_repositori(repo_dir: Path) -> list[TemuanAudit]:
    """[ID]: Mengaudit seluruh berkas aktif di dalam direktori repositori target."""
    berkas: list[Path] = []
    for item in sorted(repo_dir.rglob("*")):
        if not item.is_file():
            continue
        if any(bagian in DIR_DIABAIKAN for bagian in item.relative_to(repo_dir).parts):
            continue
        berkas.append(item)
    return audit_daftar_berkas(berkas, repo_dir)


def cetak_laporan_audit(temuan: list[TemuanAudit]) -> None:
    """[ID]: Mencetak ringkasan laporan audit keamanan ke terminal."""
    blokir = [t for t in temuan if t.tingkat == "BLOCK"]
    peringatan = [t for t in temuan if t.tingkat == "WARN"]

    if not temuan:
        print("[OK] Audit keamanan bersih: 0 BLOCK, 0 WARN.")
        return

    if blokir:
        print("!" * 60)
        print(f"  [BLOCK] Ditemukan {len(blokir)} masalah keamanan/integritas kritis:")
        for t in blokir:
            print(f"  [X] {t.file_rel} ({t.kategori}: {t.detail})")
        print("!" * 60)

    if peringatan:
        print(f"[WARN] Ditemukan {len(peringatan)} peringatan privasi/path lokal:")
        for t in peringatan:
            print(f"  [!] {t.file_rel} ({t.kategori}: {t.detail})")


def main() -> int:
    """[ID]: Titik masuk CLI standalone untuk audit keamanan repositori."""
    parser = argparse.ArgumentParser(
        description="Audit keamanan & integritas konfigurasi universal (gaya AgentShield)."
    )
    parser.add_argument(
        "--path",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Direktori repositori target (default: folder vibe_tools).",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Anggap peringatan WARN (path lokal) sebagai kegagalan exit code 1.",
    )
    args = parser.parse_args()

    temuan = audit_repositori(args.path)
    cetak_laporan_audit(temuan)

    ada_blokir = any(t.tingkat == "BLOCK" for t in temuan)
    ada_warn = any(t.tingkat == "WARN" for t in temuan)
    return 1 if (ada_blokir or (args.strict and ada_warn)) else 0


if __name__ == "__main__":
    raise SystemExit(main())
