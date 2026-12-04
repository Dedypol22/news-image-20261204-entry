#!/usr/bin/env python3
"""Runtime for news-image-20261204 entry v4.

Stdlib only: copies the pre-rendered entry.png (drawn locally by
render.py with Pillow) to the output path. No third-party imports,
no network, no fonts needed at runtime.
"""
import os
import shutil
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print(f"entry.png not found next to main.py: {source}", file=sys.stderr)
        return 1
    if len(sys.argv) > 1:
        dest = Path(sys.argv[1])
    else:
        out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
        dest = out_dir / "entry.png"
    if dest.is_dir():
        dest = dest / "entry.png"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    print(f"wrote {dest} ({dest.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
