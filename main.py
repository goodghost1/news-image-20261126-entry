"""Entrypoint for the news-image-20261126 entry.

The World Today -- Thursday 26 November 2026. The front page is
rendered in advance by gen.py and shipped in this repository as
entry.png. This program only inspects that file and copies it to
the output directory. It never draws, downloads, or regenerates
anything, so a run on the grader's read-only copy produces exactly
the shipped bytes.
"""

import hashlib
import os
import shutil
import struct
import sys

IMAGE = "entry.png"
LIMIT = 1048576
MAGIC_PNG = b"\x89PNG\r\n\x1a\n"
MAGIC_JPG = b"\xff\xd8\xff"
IEND_TAIL = b"\x00\x00\x00\x00IEND\xaeB`\x82"


def die(reason):
    print("error: " + reason, file=sys.stderr)
    raise SystemExit(1)


def check_png(blob):
    """Walk the PNG chunk list; confirm 1024x1024 and a clean IEND."""
    if len(blob) < 8 or blob[:8] != MAGIC_PNG:
        die("not a PNG file")
    if not blob.endswith(IEND_TAIL):
        die("missing IEND chunk, file looks truncated")
    if len(blob) < 33 or blob[12:16] != b"IHDR":
        die("first chunk is not IHDR")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != (1024, 1024):
        die("image is %dx%d, expected 1024x1024" % (width, height))
    pos = 8
    seen_iend = False
    while pos + 8 <= len(blob):
        size, kind = struct.unpack(">I4s", blob[pos:pos + 8])
        end = pos + 12 + size
        if end > len(blob):
            die("chunk %r overruns the file" % kind)
        if kind == b"IEND":
            seen_iend = True
            break
        pos = end
    if not seen_iend:
        die("no IEND chunk found while walking the file")


def run():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, IMAGE)
    if not os.path.isfile(source):
        die("missing " + IMAGE + " next to main.py")
    with open(source, "rb") as handle:
        blob = handle.read()
    if len(blob) > LIMIT:
        die("%s is %d bytes, over the 1048576 limit" % (IMAGE, len(blob)))
    if blob.startswith(MAGIC_PNG):
        check_png(blob)
    elif blob.startswith(MAGIC_JPG):
        if not blob.endswith(b"\xff\xd9"):
            die("JPEG is missing its EOI marker, file looks truncated")
    else:
        die("not a PNG or JPEG by its first bytes")
    digest = hashlib.sha256(blob).hexdigest()
    print("%s: %d bytes sha256 %s" % (IMAGE, len(blob), digest))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, IMAGE)
    shutil.copyfile(source, target)
    with open(target, "rb") as handle:
        copied = handle.read()
    if hashlib.sha256(copied).hexdigest() != digest:
        die("copy mismatch after writing " + target)
    print("wrote " + target)


if __name__ == "__main__":
    run()
