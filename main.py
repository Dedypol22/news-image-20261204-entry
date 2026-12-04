#!/usr/bin/env python3
"""Entrypoint for the make.fun competition news-image-20261204.

Entry v3: "The World in One Day — Friday 4 December 2026: 31 sourced
stories, all 6 continents — Papua toll 62, Kyiv mourns, US payrolls
fall 6,000, Hormuz mine claim."

The artwork was drawn ahead of time by render.py (Pillow, build-time
only) and ships inside this repository as entry.png. Version 3 keeps
the 31-story front page of v2 and redraws every story as a large,
layered scene so the page reads as pictures first. At run time this
script simply installs that bundled image where the grader expects it:
/output/entry.png. It uses nothing beyond the Python standard library
and never touches the network, so every run reproduces the exact same
bytes as the committed PNG.

The bundled image is located relative to this file's own directory,
never relative to the caller's working directory, which keeps the
program correct no matter where it is launched from.
"""

import shutil
import sys
from pathlib import Path

OUTPUT_DIR = Path("/output")
IMAGE_NAME = "entry.png"


def bundled_image_path() -> Path:
    """Return the path of the entry.png shipped next to this script."""
    script_dir = Path(__file__).resolve().parent
    return script_dir / IMAGE_NAME


def install_image() -> int:
    """Copy the bundled entry.png into /output; return an exit code."""
    source = bundled_image_path()
    if not source.is_file():
        print(f"error: bundled image not found: {source}", file=sys.stderr)
        return 1

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    destination = OUTPUT_DIR / IMAGE_NAME
    shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(install_image())
