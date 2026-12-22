"""Check render outputs before replacing published counters."""
from pathlib import Path
import sys

from PIL import Image


def check(root):
    with Image.open(root / "counter.png") as png:
        if png.format != "PNG":
            raise ValueError(f"{root}: expected PNG")
        png.verify()
    with Image.open(root / "counter.gif") as gif:
        if gif.format != "GIF" or gif.n_frames < 2 or gif.info.get("loop") != 0:
            raise ValueError(f"{root}: expected a looping animation")
        gif.seek(gif.n_frames - 1)
        gif.load()
        print(f"{root}: {gif.n_frames} frames")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
