"""Check render outputs before replacing published counters."""
from pathlib import Path
import sys

from PIL import Image


def check(root):
    for theme in ("launch-loop", "beavers", "power-trio"):
        with Image.open(root / theme / "counter.png") as png:
            if png.format != "PNG":
                raise ValueError(f"{theme}: expected PNG")
            png.verify()
        with Image.open(root / theme / "counter.gif") as gif:
            if gif.format != "GIF" or gif.n_frames < 2 or gif.info.get("loop") != 0:
                raise ValueError(f"{theme}: expected a looping animation")
            gif.seek(gif.n_frames - 1)
            gif.load()
            print(f"{theme}: {gif.n_frames} frames")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
