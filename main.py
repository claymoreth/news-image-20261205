"""Mengantarkan gambar koran satu halaman ke folder output grader.

Gambarnya merangkum 40 cerita dari Sabtu, 5 Desember 2026. Tugas script
ini hanya satu: menyalin file PNG di samping script ke direktori output
apa adanya, lalu memastikan salinannya sama persis byte demi byte.
"""

import hashlib
import os
import sys
from pathlib import Path

SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"
MAX_BYTES = 1 * 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def sha256_hex(data):
    return hashlib.sha256(data).hexdigest()


def main():
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    target = out_dir / DEST_NAME

    if target.resolve() == source.resolve():
        fail("direktori output sama dengan direktori sumber")

    if not source.is_file():
        fail(f"sumber tidak ditemukan: {source}")
    try:
        payload = source.read_bytes()
    except OSError as exc:
        fail(f"tidak bisa membaca sumber: {exc}")
    if len(payload) == 0:
        fail("sumber kosong")
    if len(payload) > MAX_BYTES:
        fail(f"sumber melebihi batas {MAX_BYTES} byte")
    if not payload.startswith(PNG_MAGIC):
        fail("sumber bukan file PNG")

    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        target.write_bytes(payload)
    except OSError as exc:
        fail(f"tidak bisa menulis output: {exc}")

    try:
        copied = target.read_bytes()
    except OSError as exc:
        fail(f"tidak bisa membaca kembali output: {exc}")
    if len(copied) != len(payload) or sha256_hex(copied) != sha256_hex(payload):
        fail("salinan tidak sama dengan sumber")

    print(f"ok: {target} ({len(payload)} byte)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
