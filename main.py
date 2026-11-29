"""main.py — entrypoint for news-image-20261129.

Draws THE WORLD IN ONE DAY, a 1024x1024 broadsheet of Sunday
29 November 2026, and writes it to /output/entry.png (or to the
directory named by MAKEFUN_OUTPUT_DIR). Pure standard library;
deterministic: two runs write byte-identical files.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from draw_poster import build_poster, story_count


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    png = build_poster()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes, %d stories)" % (path, len(png), story_count()))


if __name__ == "__main__":
    main()
