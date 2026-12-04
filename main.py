# A news-image entry (Python 3.13, standard library only): the frontpage is
# poster.png beside this file, and the program copies it to /output/entry.png.
# Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for /output:
#   mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
#
# The poster is validated before copying: it must exist, be a real PNG
# (magic bytes + IHDR), and be exactly 1024x1024. After the copy, the
# output's byte size is verified against the source, so a truncated or
# wrong poster fails loudly instead of silently submitting a bad image.
# Every step is deterministic: two runs write byte-identical output.

import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
POSTER = os.path.join(HERE, "poster.png")
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("ERROR: " + message, file=sys.stderr)
    sys.exit(1)


def validate_poster(path):
    if not os.path.isfile(path):
        fail("poster.png not found at " + path)
    with open(path, "rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or header[:8] != PNG_MAGIC:
        fail("poster.png is not a PNG file (bad magic bytes)")
    length, chunk_type = struct.unpack(">I4s", header[8:16])
    if chunk_type != b"IHDR" or length != 13:
        fail("poster.png has no valid IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        fail("poster.png is %dx%d, expected %dx%d"
             % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT))
    return os.path.getsize(path)


def main():
    expected_size = validate_poster(POSTER)
    os.makedirs(OUT, exist_ok=True)
    dest = os.path.join(OUT, "entry.png")
    shutil.copyfile(POSTER, dest)
    actual_size = os.path.getsize(dest)
    if actual_size != expected_size:
        fail("copied entry.png is %d bytes, expected %d"
             % (actual_size, expected_size))
    print("entry.png written: %d bytes, %dx%d PNG"
          % (actual_size, EXPECTED_WIDTH, EXPECTED_HEIGHT))


if __name__ == "__main__":
    main()
