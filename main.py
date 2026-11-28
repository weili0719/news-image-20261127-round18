#!/usr/bin/env python3
"""Entry point for the round-18 front page (news-image-20261127).

The graded program is a stdlib-only stub: it copies the pre-rendered
entry.jpg (drawn on the build machine by compose.py, which is committed
alongside it) to /output/entry.png and verifies the copy byte for byte
with SHA-256. No fonts, no network, no third-party modules, no
randomness. Running it twice produces the same bytes.
"""
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.jpg")
OUT = "/output/entry.png"
EXPECTED_SHA256 = ("2a5475530bce945e1ec8b5cd010642257a4a7584a245c4b1d2396b3457"
                   "352b67")


def main():
    with open(SRC, "rb") as f:
        data = f.read()
    if len(data) > 1024 * 1024:
        print("entry.jpg exceeds 1 MiB: %d bytes" % len(data),
              file=sys.stderr)
        return 1
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print("entry.jpg sha256 mismatch: got %s" % digest,
              file=sys.stderr)
        return 1
    os.makedirs("/output", exist_ok=True)
    shutil.copyfile(SRC, OUT)
    with open(OUT, "rb") as f:
        copied = f.read()
    if hashlib.sha256(copied).hexdigest() != EXPECTED_SHA256:
        print("copied file sha256 mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, sha256 %s)"
          % (OUT, len(copied), EXPECTED_SHA256))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
