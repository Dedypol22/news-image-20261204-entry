#!/usr/bin/env python3
"""Entry program for make.fun news-image-20261204.

Friday 4 December 2026: 29 sourced stories, all 6 continents —
Papua 62 killed, Kyiv mourns 13, Bitcoin $51,835, US jobs due, Italy strike.

Stdlib only, no network. Copies the bundled entry.png (rendered at build
time by render.py with Pillow) to /output/entry.png. The source image is
resolved relative to this file's own directory, never the current working
directory, so the program works from any cwd. Output is byte-identical on
every run because it is a verbatim copy of the bundled PNG.
"""

import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = "/output"
    dst = os.path.join(out_dir, "entry.png")
    if not os.path.isfile(src):
        print(f"missing bundled image: {src}", file=sys.stderr)
        return 1
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
