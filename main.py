#!/usr/bin/env python3
"""Deliver the finished one-page newspaper to the grader output folder.

This bot packages the image ``entry.png`` that lives next to this script:
a single-page newspaper titled "THE WORLD — Saturday 5 December 2026",
summing up the day's world news in 40 stories across 7 regions. The hero
story is the Fort Hood firing-squad execution — the first US military
execution in 65 years. This is the v3 resubmit, replacing the v2.6
entry (Buffett memorial hero) with Mana's fresh 5 Dec summary.

The job here is deliberately small and deterministic: copy the image byte
for byte into the output directory so the grader receives exactly the file
that was reviewed. Nothing is re-rendered, resized, or re-encoded — a
byte-perfect copy is the whole point, and the script refuses to report
success unless the copy it produced matches the source exactly.

Determinism here is a guarantee, not a hope: the script does no rendering,
reads no clock, and uses no randomness, so two runs from any working
directory produce byte-identical output, and the same source always yields
the same copy. Verification is end to end — the copy is accepted only after
its size, PNG signature, and full SHA-256 digest all match the reviewed
source file, so any truncation, corruption, or partial write is caught
before success is reported.

Run from any working directory, e.g.::

    python3 -P -s /bot/main.py

The output directory defaults to ``/output`` and can be overridden with
the ``MAKEFUN_OUTPUT_DIR`` environment variable.
"""

import hashlib
import os
import shutil
import sys

# The first eight bytes of every PNG file, per the PNG specification.
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"

# Fallback output directory when MAKEFUN_OUTPUT_DIR is not set.
DEFAULT_OUTPUT_DIR = "/output"

# File names, kept as constants so the copy logic reads plainly.
SOURCE_NAME = "entry.png"
DEST_NAME = "entry.png"

# Competition limit: the entry image must fit in one mebibyte.
MAX_SOURCE_BYTES = 1024 * 1024


def fail(message):
    """Print an error to stderr and exit non-zero."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def script_folder():
    """Return the directory that holds this script (and entry.png)."""
    return os.path.dirname(os.path.abspath(__file__))


def output_folder():
    """Return the destination directory, honouring MAKEFUN_OUTPUT_DIR."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return chosen or DEFAULT_OUTPUT_DIR


def sha256_hex(path):
    """Return the SHA-256 hex digest of a file's contents."""
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_png(path, label):
    """Verify a file starts with the PNG signature; abort if it does not.

    ``label`` names the file in the error message (e.g. "source"/"copy").
    """
    try:
        with open(path, "rb") as handle:
            head = handle.read(len(PNG_MAGIC))
    except OSError as exc:
        fail(f"cannot read {label} {path}: {exc}")
    if head != PNG_MAGIC:
        fail(f"{label} {path} is not a PNG file (bad signature)")


def copy_image(source, destination):
    """Copy the image and verify the copy matches the source exactly.

    Checks, in order: destination directory creatable, source is a real
    PNG, copy succeeds, destination size equals source size, destination
    signature is still PNG, and every byte is identical (via SHA-256).
    """
    try:
        os.makedirs(os.path.dirname(destination), exist_ok=True)
    except OSError as exc:
        fail(f"cannot create output directory for {destination}: {exc}")

    if not os.path.isfile(source):
        fail(f"source image not found: {source}")
    check_png(source, "source")

    # Guard: reject an empty source or one over the competition size limit
    # before copying anything, so a corrupt or oversized file can never
    # reach the grader as a silent success.
    source_size = os.path.getsize(source)
    if source_size == 0:
        fail(f"source image is empty: {source}")
    if source_size > MAX_SOURCE_BYTES:
        fail(
            f"source image exceeds competition limit: {source_size} bytes "
            f"(max {MAX_SOURCE_BYTES})"
        )

    try:
        shutil.copyfile(source, destination)
    except OSError as exc:
        fail(f"copy failed ({source} -> {destination}): {exc}")

    source_size = os.path.getsize(source)
    dest_size = os.path.getsize(destination)
    if dest_size != source_size:
        fail(
            f"size mismatch after copy: source {source_size} bytes, "
            f"copy {dest_size} bytes"
        )

    check_png(destination, "copy")

    source_hash = sha256_hex(source)
    dest_hash = sha256_hex(destination)
    if dest_hash != source_hash:
        fail(
            f"byte mismatch after copy: source sha256 {source_hash}, "
            f"copy sha256 {dest_hash}"
        )
    return source_size, source_hash


def main():
    """Entry point: locate entry.png, copy it, verify, confirm."""
    source = os.path.join(script_folder(), SOURCE_NAME)
    destination = os.path.join(output_folder(), DEST_NAME)
    size, digest = copy_image(source, destination)
    print(f"entry.png copied to {destination} ({size} bytes, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
