# -*- coding: utf-8 -*-
"""
Skrip Otomasi Git Staging, Commit & Push untuk Repositori 'vibe_tools'.
Fitur: Khusus mengelola 'vibe_tools', pengaman berkas rahasia & berkas besar (>50MB/100MB),
pembersihan desktop.ini, penanganan submodule/standalone, serta sinkronisasi remote origin.
"""

import os
import sys
import re
import argparse
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

# Memastikan output terminal Windows menggunakan encoding UTF-8
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8"); sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

BATAS_UKURAN_PERINGATAN_MB = 50
BATAS_UKURAN_MAKSIMAL_MB = 100
REPO_DIR = Path(__file__).resolve().parent

POLA_RAHASIA = [
    (re.compile(r"sk-or-v1-[0-9a-zA-Z]{32,}"), "OpenRouter API Key"),
    (re.compile(r"sk-[0-9a-zA-Z]{32,}"), "OpenAI / Anthropic API Key"),
    (re.compile(r"ghp_[0-9a-zA-Z]{36,}"), "GitHub Personal Access Token"),
    (re.compile(r"github_pat_[0-9a-zA-Z_]{60,}"), "GitHub Fine-Grained Token"),
    (re.compile(r"AIzaSy[0-9a-zA-Z_-]{30,}"), "Google API Key"),
]
NAMA_FILE_BERBAHAYA = (".env", "openrouter_api_key.txt", "id_rsa", "id_ed25519", "credentials.json", "secret.json")
POLA_PENANDA_KONFLIK = re.compile(
    r"^<{7} .*\r?\n[\s\S]*?^={7}\r?\n[\s\S]*?^>{7} ",
    re.MULTILINE,
)


def cetak_garis(karakter: str = "=", panjang: int = 60) -> None:
    """Mencetak garis pemisah untuk format CLI."""
    print(karakter * panjang)


def dapatkan_git_dir(repo_dir: Path = REPO_DIR) -> Path:
    """Mengembalikan lokasi folder .git (mendukung submodule bertipe file gitdir)."""
    git_item = repo_dir / ".git"
    if git_item.is_file():
        try:
            k = git_item.read_text(encoding="utf-8").strip()
            if k.startswith("gitdir:"):
                g_path = (repo_dir / k.split(":", 1)[1].strip()).resolve()
                if g_path.exists():
                    return g_path
        except Exception:
            pass
    return git_item


def siapkan_lingkungan_git(repo_dir: Path) -> dict:
    """Menyiapkan env GIT jika target submodule (.git bertipe file) untuk mencegah error chdir."""
    env = os.environ.copy()
    if (repo_dir / ".git").is_file():
        g_path = dapatkan_git_dir(repo_dir)
        if g_path.exists():
            env["GIT_DIR"], env["GIT_WORK_TREE"] = str(g_path), str(repo_dir.resolve())
    return env


def jalankan_perintah(perintah, repo_dir: Path = REPO_DIR, tangkap_output: bool = True):
    """Menjalankan perintah Git pada repositori target."""
    try:
        hasil = subprocess.run(
            perintah,
            cwd=str(repo_dir),
            env=siapkan_lingkungan_git(repo_dir),
            shell=isinstance(perintah, str),
            capture_output=tangkap_output,
            text=True,
            encoding="utf-8",
            errors="replace"
        )
        return hasil.returncode, (hasil.stdout or "").rstrip(), (hasil.stderr or "").strip()
    except Exception as e:
        return -1, "", str(e)


def bersihkan_desktop_ini(repo_dir: Path = REPO_DIR) -> int:
    """Membersihkan berkas desktop.ini dari repo dan folder .git."""
    total, targets = 0, [repo_dir]
    git_dir = dapatkan_git_dir(repo_dir)
    if git_dir.is_dir():
        targets.append(git_dir)

    for t in targets:
        try:
            for item in t.rglob("desktop.ini"):
                item.unlink(missing_ok=True)
                total += 1
        except Exception:
            pass
    return total


def cek_prasyarat(repo_dir: Path = REPO_DIR) -> None:
    """Memverifikasi Git terpasang dan target adalah repositori Git yang sah."""
    if jalankan_perintah("git --version", repo_dir=repo_dir)[0] != 0:
        print("[GAGAL] Git tidak terdeteksi di sistem PATH."); sys.exit(1)
    k, out, _ = jalankan_perintah("git rev-parse --is-inside-work-tree", repo_dir=repo_dir)
    if k != 0 or out != "true":
        print(f"[GAGAL] Target ({repo_dir}) bukan repositori Git."); sys.exit(1)
    bersihkan_desktop_ini(repo_dir)


def dapatkan_branch_aktif(repo_dir: Path = REPO_DIR) -> str:
    """Mengambil nama branch git aktif dengan deteksi cerdas saat detached HEAD atau rebase."""
    kode, out, _ = jalankan_perintah("git branch --show-current", repo_dir=repo_dir)
    if kode == 0 and out and out != "HEAD":
        return out

    # 1. Cek apakah sedang proses rebase (ambil branch asli dari file head-name)
    git_dir = dapatkan_git_dir(repo_dir)
    for r_dir in ("rebase-merge", "rebase-apply"):
        head_file = git_dir / r_dir / "head-name"
        if head_file.exists():
            try:
                ref = head_file.read_text(encoding="utf-8").strip()
                if ref.startswith("refs/heads/"):
                    return ref.replace("refs/heads/", "")
            except Exception:
                pass

    kode, out, _ = jalankan_perintah("git rev-parse --abbrev-ref origin/HEAD", repo_dir=repo_dir)
    return out.split("/", 1)[1].strip() if kode == 0 and out and "/" in out and not out.endswith("/HEAD") else "main"


def dapatkan_remote_info(nama_remote: str = "origin", repo_dir: Path = REPO_DIR) -> str:
    """
[ID]: Mengambil URL remote origin.
[EN]: Get the remote origin URL.
"""
    kode, out, _ = jalankan_perintah(f"git remote get-url {nama_remote}", repo_dir=repo_dir)
    return re.sub(r"://[^@]+@", "://***@", out) if kode == 0 and out else ""


def dapatkan_daftar_perubahan(repo_dir: Path = REPO_DIR):
    """Mengambil daftar berkas yang mengalami perubahan."""
    kode, out, _ = jalankan_perintah("git status --porcelain", repo_dir=repo_dir)
    return [(b[:2].strip(), b[3:].strip().strip('"')) for b in out.splitlines() if len(b) >= 4] if (kode == 0 and out) else []


def cek_file_berukuran_besar(daftar_perubahan, repo_dir: Path = REPO_DIR):
    """Mengecek berkas yang melebihi batas ukuran GitHub (>50MB / >100MB)."""
    file_besar = []
    for _, pf in daftar_perubahan:
        p = repo_dir / (pf.split(" -> ")[-1].strip() if " -> " in pf else pf)
        if p.is_file():
            try:
                mb = p.stat().st_size / (1024 * 1024)
                if mb >= BATAS_UKURAN_PERINGATAN_MB:
                    file_besar.append((pf, mb))
            except Exception:
                pass
    return file_besar


def cek_kebocoran_rahasia(daftar_perubahan, repo_dir: Path = REPO_DIR):
    """Mendeteksi berkas rahasia atau token API yang tidak sengaja ter-stage."""
    temuan = []
    for _, pf in daftar_perubahan:
        p = repo_dir / (pf.split(" -> ")[-1].strip() if " -> " in pf else pf)
        nb = p.name.lower()
        if nb in NAMA_FILE_BERBAHAYA or nb.startswith(".env."):
            temuan.append((pf, "Kredensial Sensitif", p.name)); continue
        if p.is_file() and p.stat().st_size <= 1024 * 1024:
            try:
                txt = p.read_text(encoding="utf-8", errors="ignore")
                for reg, lbl in POLA_RAHASIA:
                    for c in reg.findall(txt):
                        if not any(k in c.lower() for k in ("xxxx", "tempel", "placeholder", "...")):
                            temuan.append((pf, f"Token {lbl}", c[:10] + "..." + c[-4:]))
            except Exception:
                pass
    return temuan


def cek_unpushed_commits(branch: str, repo_dir: Path = REPO_DIR):
    """Memeriksa daftar commit lokal yang belum dikirim ke origin."""
    kode, out, _ = jalankan_perintah(f"git log origin/{branch}..HEAD --oneline", repo_dir=repo_dir)
    return out.splitlines() if kode == 0 and out else []


def cek_status_bentrok(repo_dir: Path = REPO_DIR) -> Tuple[Optional[str], List[str]]:
    """Mendeteksi status operasi Git yang terhenti akibat konflik serta daftar berkas unmerged."""
    git_dir = dapatkan_git_dir(repo_dir)
    status_ops: Optional[str] = None
    if (git_dir / "rebase-merge").exists() or (git_dir / "rebase-apply").exists():
        status_ops = "REBASE"
    elif (git_dir / "MERGE_HEAD").exists():
        status_ops = "MERGE"
    elif (git_dir / "CHERRY_PICK_HEAD").exists():
        status_ops = "CHERRY-PICK"

    kode, out, _ = jalankan_perintah("git diff --name-only --diff-filter=U", repo_dir=repo_dir)
    file_bentrok = [b.strip() for b in out.splitlines() if b.strip()] if (kode == 0 and out) else []
    return status_ops, file_bentrok


def cek_penanda_konflik(daftar_perubahan, repo_dir: Path = REPO_DIR) -> List[str]:
    """Memindai berkas berubah untuk memastikan tidak ada penanda konflik Git yang tertinggal."""
    berkas_bermasalah: List[str] = []
    for _, pf in daftar_perubahan:
        rel = pf.split(" -> ")[-1].strip() if " -> " in pf else pf
        p = repo_dir / rel
        if p.is_file() and p.stat().st_size <= 1024 * 1024:
            try:
                txt = p.read_text(encoding="utf-8", errors="ignore")
                if POLA_PENANDA_KONFLIK.search(txt):
                    berkas_bermasalah.append(rel)
            except Exception:
                pass
    return berkas_bermasalah


def tampilkan_peringatan_bentrok(
    status_ops: Optional[str],
    file_bentrok: List[str],
    konteks: str = "pra-push",
) -> None:
    """Menampilkan peringatan terstruktur dan langkah pemulihan saat konflik Git terdeteksi."""
    cetak_garis("!")
    if konteks == "penanda-konflik":
        print("   [BENTROK TERDETEKSI] PENANDA KONFLIK GIT MASIH TERTINGGAL!")
    elif konteks == "rebase":
        print("   [BENTROK SAAT SINKRONISASI] GIT PULL --REBASE TERHENTI KARENA KONFLIK!")
    else:
        print(f"   [BENTROK TERDETEKSI] OPERASI GIT ({status_ops or 'KONFLIK'}) BELUM SELESAI!")
    cetak_garis("-")
    print("Proses dibatalkan agar kode bermasalah/konflik tidak ikut ter-commit atau ter-push.")
    if file_bentrok:
        print(f"\nBerkas terdampak ({len(file_bentrok)} berkas):")
        for f in file_bentrok:
            print(f"  [X] {f}")
    print("\nLangkah pemulihan yang disarankan:")
    if status_ops == "REBASE":
        print("  1. Selesaikan bentrok dan hapus penanda <<<<<<< / ======= / >>>>>>> di berkas terkait.")
        print("  2. Tandai selesai: git -C vibe_tools add <berkas>")
        print("  3. Lanjutkan rebase: git -C vibe_tools rebase --continue")
        print("  • Atau batalkan rebase: git -C vibe_tools rebase --abort")
    elif status_ops == "MERGE":
        print("  1. Selesaikan bentrok dan hapus penanda konflik lalu commit hasil merge.")
        print("  • Atau batalkan merge: git -C vibe_tools merge --abort")
    elif status_ops == "CHERRY-PICK":
        print("  1. Selesaikan bentrok lalu jalankan: git -C vibe_tools cherry-pick --continue")
        print("  • Atau batalkan cherry-pick: git -C vibe_tools cherry-pick --abort")
    else:
        print("  • Bersihkan seluruh blok <<<<<<< / ======= / >>>>>>> di berkas di atas sebelum mengulang push.")
    cetak_garis("!")


def tampilkan_ringkasan(branch: str, remote_url: str, perubahan, unpushed) -> bool:
    """Menampilkan ringkasan status repositori vibe_tools."""
    cetak_garis("=")
    print(f" RINGKASAN STATUS GITHUB (vibe_tools) -> Branch: {branch}")
    print(f" Remote URL: {remote_url or '(Belum ada remote origin)'}")
    cetak_garis("-")
    if not perubahan and not unpushed:
        print("[INFO] Repositori bersih! Tidak ada perubahan berkas atau commit tertunda.")
        cetak_garis("="); return False
    if perubahan:
        print(f"Perubahan Berkas ({len(perubahan)} berkas):")
        for st, f in perubahan:
            tag = "[MODIFIED]" if st == "M" else "[UNTRACKED]" if st == "??" else f"[{st}]"
            print(f"  {tag:<12} {f}")
    if unpushed:
        cetak_garis("-")
        print(f"Commit Lokal Belum Di-Push ({len(unpushed)} commit):")
        for c in unpushed:
            print(f"  * {c}")
    cetak_garis("="); return True


def tanya_konfirmasi(pertanyaan: str, default_ya: bool = True) -> bool:
    """Meminta konfirmasi dari pengguna (y/n)."""
    pilihan = "[Y/n]" if default_ya else "[y/N]"
    while True:
        jawab = input(f"{pertanyaan} {pilihan}: ").strip().lower()
        if not jawab: return default_ya
        if jawab in ("y", "ya", "yes"): return True
        if jawab in ("n", "tidak", "no"): return False
        print("Harap ketik 'y' atau 'n'.")


def proses_git_push(pesan_commit: str = None, auto_confirm: bool = True, lakukan_pull: bool = True) -> bool:
    """Alur eksekusi git add, commit, pull rebase, dan push untuk vibe_tools."""
    cek_prasyarat()
    status_ops, file_bentrok = cek_status_bentrok()
    if status_ops or file_bentrok:
        tampilkan_peringatan_bentrok(status_ops, file_bentrok, "pra-push")
        return False

    branch, remote_url = dapatkan_branch_aktif(), dapatkan_remote_info()
    if not remote_url:
        print("[PERINGATAN] Remote 'origin' belum terpasang."); return False

    perubahan, unpushed = dapatkan_daftar_perubahan(), cek_unpushed_commits(branch)
    if not tampilkan_ringkasan(branch, remote_url, perubahan, unpushed):
        return True

    file_besar = cek_file_berukuran_besar(perubahan)
    if file_besar:
        print("\n[PERINGATAN] Berkas berukuran besar terdeteksi:")
        for pf, uk in file_besar:
            print(f"  - {pf}: {uk:.2f} MB")
            if uk >= BATAS_UKURAN_MAKSIMAL_MB:
                print("    ^ DIBLOKIR: File >100MB dilarang oleh GitHub."); return False

    kebocoran = cek_kebocoran_rahasia(perubahan)
    if kebocoran:
        cetak_garis("!")
        print("   [BAHAYA KEAMANAN] TERDETEKSI KREDENSIAL / API KEY RAHASIA!")
        for pf, lbl, inf in kebocoran:
            print(f"  [X] {pf} ({lbl}: {inf})")
        cetak_garis("!"); return False

    file_penanda = cek_penanda_konflik(perubahan)
    if file_penanda:
        tampilkan_peringatan_bentrok(None, file_penanda, "penanda-konflik")
        return False

    if perubahan:
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        pesan_default = f"Pembaruan modul vibe_tools: {waktu}"
        if not pesan_commit:
            pesan_commit = pesan_default if auto_confirm else (input(f"\nPesan commit [{pesan_default}]: ").strip() or pesan_default)

        print("\n[1/3] Menambahkan berkas: git add -A")
        kode, _, err = jalankan_perintah("git add -A")
        if kode != 0:
            print(f"[GAGAL] git add: {err}"); return False

        print(f"[2/3] Membuat commit: git commit -m \"{pesan_commit}\"")
        kode, out, err = jalankan_perintah(["git", "commit", "-m", pesan_commit])
        if kode != 0 and "nothing to commit" not in (err + out).lower():
            print(f"[GAGAL] git commit: {err or out}"); return False

    if lakukan_pull:
        bersihkan_desktop_ini()
        print(f"\n[*] Sinkronisasi remote: git pull --rebase origin {branch}")
        kode_pull, out_pull, err_pull = jalankan_perintah(f"git pull --rebase origin {branch}")
        if kode_pull != 0:
            status_ops, file_bentrok = cek_status_bentrok()
            gabung = f"{out_pull}\n{err_pull}".lower()
            if status_ops or file_bentrok or "conflict" in gabung or "could not apply" in gabung:
                tampilkan_peringatan_bentrok(status_ops or "REBASE", file_bentrok, "rebase")
            else:
                print(f"\n[GAGAL] Sinkronisasi remote gagal (push dibatalkan):\n{err_pull or out_pull}")
            return False

    if not auto_confirm and not tanya_konfirmasi(f"\nKirim commit vibe_tools ke GitHub branch '{branch}'?", default_ya=True):
        print("[BATAL] Push dibatalkan."); return True

    status_ops, file_bentrok = cek_status_bentrok()
    if status_ops or file_bentrok:
        tampilkan_peringatan_bentrok(status_ops, file_bentrok, "rebase")
        return False

    # Deteksi apakah saat ini detached HEAD agar push refspec tepat sasaran
    kode, cur_b, _ = jalankan_perintah("git branch --show-current")
    is_detached = (kode != 0 or not cur_b or cur_b == "HEAD")

    if is_detached:
        print(f"\n[3/3] Mengirim ke GitHub (detached HEAD): git push origin HEAD:refs/heads/{branch} ...")
        kode, out, err = jalankan_perintah(f"git push origin HEAD:refs/heads/{branch}")
    else:
        print(f"\n[3/3] Mengirim ke GitHub: git push -u origin {branch} ...")
        kode, out, err = jalankan_perintah(f"git push -u origin {branch}")
    if kode == 0:
        cetak_garis("=")
        print("     BERHASIL! vibe_tools TELAH DI-PUSH KE GITHUB")
        cetak_garis("="); return True
    print(f"\n[GAGAL] Push vibe_tools gagal:\n{err or out}"); return False


def main():
    """
[ID]: Fungsi utama CLI.
[EN]: Main CLI function.
"""
    parser = argparse.ArgumentParser(description="Otomasi Git commit & push khusus modul vibe_tools.")
    parser.add_argument("-m", "--message", type=str, default=None, help="Pesan commit kustom.")
    parser.add_argument("-i", "--interactive", action="store_true", help="Mode konfirmasi manual.")
    parser.add_argument("-y", "--yes", action="store_true", default=True, help="Auto konfirmasi (default: aktif).")
    parser.add_argument("--no-pull", action="store_true", help="Lewati git pull --rebase.")
    parser.add_argument("-s", "--status", action="store_true", help="Hanya tampilkan status.")
    args = parser.parse_args()

    if args.status:
        cek_prasyarat()
        b = dapatkan_branch_aktif()
        tampilkan_ringkasan(b, dapatkan_remote_info(), dapatkan_daftar_perubahan(), cek_unpushed_commits(b))
        status_ops, file_bentrok = cek_status_bentrok()
        if status_ops or file_bentrok:
            tampilkan_peringatan_bentrok(status_ops, file_bentrok, "pra-push")
        return

    if not proses_git_push(args.message, not args.interactive, not args.no_pull):
        sys.exit(1)


if __name__ == "__main__":
    main()
