#!/usr/bin/env python3
"""Entry program for make.fun "Funniest Screenshot On Your Phone".

Copies the bundled screenshot (screenshot.png) to /output/entry.png and
checks the gate: a whole PNG, at most 1 MiB and 1024 by 1024 pixels.
The copy is verified byte for byte against the bundled file, so the
graded image is exactly the one built and reviewed in this repository.
Standard library only, no network, deterministic.
"""
import hashlib
import os
import shutil
import struct

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshot.png")
DEST = "/output/entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def png_dimensions(path):
    with open(path, "rb") as fh:
        header = fh.read(33)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk first")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    os.makedirs(os.path.dirname(DEST), exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    if sha256_of(SOURCE) != sha256_of(DEST):
        raise ValueError("copied entry.png differs from screenshot.png")
    size = os.path.getsize(DEST)
    width, height = png_dimensions(DEST)
    assert size <= MAX_BYTES, f"entry.png is {size} bytes, over 1 MiB"
    assert width <= MAX_SIDE and height <= MAX_SIDE, (
        f"entry.png is {width}x{height}, over 1024x1024")
    print(f"wrote {DEST}: {width}x{height} PNG, {size} bytes, "
          f"sha256 {sha256_of(DEST)[:16]}...")


if __name__ == "__main__":
    main()
