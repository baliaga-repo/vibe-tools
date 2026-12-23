"""
[ID]: Antigravity PostToolUse Python Gate Hook untuk `edit_file` dan `write_file`.
Menjalankan pemeriksaan cepat in-process (`py_compile` + deteksi nama tak terdefinisi
via `pyflakes` jika tersedia) pada file `.py`. Mengembalikan `{}` saat bersih (tanpa noise).
"""

from __future__ import annotations

import json
import os
import py_compile
import sys
from typing import Any


def cek_pyflakes_kritis(file_path: str) -> list[str]:
    """
    [ID]: Menjalankan pyflakes in-process (jika terpasang) dan menyaring error kritis
    (undefined name, referenced before assignment, duplicate argument, syntax error).
    """
    try:
        from pyflakes import api as pyflakes_api
    except ImportError:
        return []

    pesan_kritis: list[str] = []
    kata_kunci_kritis = (
        "undefined name",
        "referenced before assignment",
        "duplicate argument",
        "cannot assign",
        "invalid syntax",
        "return with argument inside generator",
    )

    class _Collector:
        def unexpectedError(self, filename: str, msg: Any) -> None:
            pesan_kritis.append(f"{os.path.basename(filename)}: {msg}")

        def syntaxError(
            self,
            filename: str,
            msg: Any,
            lineno: int | None,
            offset: int | None,
            text: str | None,
        ) -> None:
            pesan_kritis.append(f"{os.path.basename(filename)}:{lineno or '?'}: SyntaxError: {msg}")

        def flake(self, message: Any) -> None:
            teks = str(message)
            teks_lower = teks.lower()
            if any(k in teks_lower for k in kata_kunci_kritis):
                pesan_kritis.append(teks)

    try:
        pyflakes_api.checkPath(file_path, _Collector())
    except Exception:
        return []

    return pesan_kritis


def validasi_file_python(file_path: str) -> list[str]:
    """[ID]: Memvalidasi file `.py` dengan `py_compile` dan `pyflakes` kritis."""
    if not file_path or not file_path.lower().endswith(".py"):
        return []
    if not os.path.isfile(file_path):
        return []

    errors: list[str] = []
    try:
        py_compile.compile(file_path, doraise=True)
    except py_compile.PyCompileError as exc:
        errors.append(str(exc).strip())
        return errors
    except Exception:
        return []

    errors.extend(cek_pyflakes_kritis(file_path))
    return errors


def main() -> int:
    """[ID]: Membaca payload PostToolUse dari stdin dan mengembalikan hasil validasi."""
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except Exception:
        print("{}")
        return 0

    # Jangan timpa pesan error jika tool edit_file/write_file sendiri gagal
    if payload.get("error"):
        print("{}")
        return 0

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    target_path = args.get("Path") or args.get("path") or ""

    errors = validasi_file_python(str(target_path))
    if not errors:
        print("{}")
        return 0

    nama_file = os.path.basename(str(target_path))
    ringkasan = "\n".join(f"- {err}" for err in errors[:10])
    pesan = (
        f"[PYGATE ERROR] File {nama_file} tersimpan, namun ditemukan error:\n"
        f"{ringkasan}\n"
        "Segera perbaiki error di atas sebelum melanjutkan."
    )
    print(json.dumps({"overwriteResult": pesan}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
