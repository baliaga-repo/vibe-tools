"""
[ID]: Antigravity PreToolUse Guardrail Hook untuk perintah terminal (`run_command`).
Memblokir perintah destruktif secara deterministik (`deny`) dan mewajibkan konfirmasi
pengguna (`force_ask`) untuk `git commit` / `git push` agar tidak pernah jalan otomatis.
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any

# Pola perintah destruktif yang diblokir keras (hard deny)
POLA_DENY: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"(?i)\bgit\b[^;&|]*\bpush\b[^;&|]*(?:--force\b|-f\b)"),
        "Diblokir oleh vibe-pre-tool-guard: `git push --force / -f` tidak diizinkan.",
    ),
    (
        re.compile(r"(?i)\bgit\b[^;&|]*\breset\s+--hard\b"),
        "Diblokir oleh vibe-pre-tool-guard: `git reset --hard` berisiko menghapus perubahan lokal.",
    ),
    (
        re.compile(r"(?i)\bgit\b[^;&|]*\bclean\s+-[a-z]*f[a-z]*d"),
        "Diblokir oleh vibe-pre-tool-guard: `git clean -fd` berisiko menghapus file untracked permanen.",
    ),
    (
        re.compile(r"(?i)\brm\s+-[a-z]*r[a-z]*f[a-z]*\s+(?:/|~|\$HOME|\*)\b"),
        "Diblokir oleh vibe-pre-tool-guard: perintah `rm -rf` pada path berbahaya.",
    ),
    (
        re.compile(
            r"(?i)\bRemove-Item\b[^;&|]*-Recurse[^;&|]*-Force[^;&|]*(?:[A-Za-z]:\\(?:\s|$|[\"'])|\$env:USERPROFILE|~)"
        ),
        "Diblokir oleh vibe-pre-tool-guard: `Remove-Item -Recurse -Force` pada root/home path.",
    ),
    (
        re.compile(r"(?i)\b(?:format\s+[a-z]:|del\s+/[fqs\s]+[\"']?[a-z]:\\)"),
        "Diblokir oleh vibe-pre-tool-guard: perintah penghapusan/format drive sistem.",
    ),
]

# Pola perintah yang wajib mendapat persetujuan eksplisit pengguna (force_ask)
POLA_FORCE_ASK: list[tuple[re.Pattern[str], str]] = [
    (
        re.compile(r"(?i)(?:^|[;&|]\s*)git\s+(?:-C\s+(?:\"[^\"]+\"|\S+)\s+)?(?:commit|push)\b"),
        "Konfirmasi wajib (vibe-pre-tool-guard): `git commit` / `git push` tidak boleh berjalan otomatis.",
    ),
]


def evaluasi_perintah(command_line: str) -> dict[str, Any]:
    """[ID]: Mengevaluasi string CommandLine terhadap aturan deny dan force_ask."""
    cmd = (command_line or "").strip()
    if not cmd:
        return {"decision": "allow"}

    for pola, alasan in POLA_DENY:
        if pola.search(cmd):
            return {"decision": "deny", "reason": alasan}

    for pola, alasan in POLA_FORCE_ASK:
        if pola.search(cmd):
            return {"decision": "force_ask", "reason": alasan}

    return {"decision": "allow"}


def main() -> int:
    """[ID]: Membaca payload PreToolUse dari stdin dan menulis keputusan protojson ke stdout."""
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        # Fail-open agar error parsing tidak memblokir IDE
        print(json.dumps({"decision": "allow"}))
        return 0

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    command_line = args.get("CommandLine") or args.get("commandLine") or ""

    hasil = evaluasi_perintah(str(command_line))
    print(json.dumps(hasil, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
