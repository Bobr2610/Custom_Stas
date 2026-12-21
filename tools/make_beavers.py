"""Rebuild the editable beaver artwork from its layers."""
from bisect import bisect_right
from itertools import accumulate
from pathlib import Path
from tempfile import TemporaryDirectory
import random
import sys
import tomllib
from PIL import Image, ImageDraw, ImageSequence

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from render import save_gif

NEAREST=Image.Resampling.NEAREST

def load_layer(directory, layout):
    size = layout["width"], layout["height"]
    with Image.open(directory / layout["file"]) as source:
        images, delays = [], []
        for frame in ImageSequence.Iterator(source):
            images.append(frame.convert("RGBA").resize(size, NEAREST))
            delays.append(max(20, frame.info.get("duration", 100)))
    return images, list(accumulate(delays))


def compose_frames(config,directory):
    scene = config["scene"]
    size = scene["width"], scene["height"]
    frame_ms = scene["frame_ms"]
    total_ms = scene["seconds"] * 1000
    if frame_ms < 20 or frame_ms % 10 or total_ms % frame_ms:
        raise ValueError("frame_ms must be a multiple of 10 (at least 20) and divide the loop duration.")
    layers = [(layout, *load_layer(directory,layout)) for layout in config["layers"]]
    rng = random.Random(42)
    streaks = [(rng.random(), rng.random(), rng.random()) for _ in range(54)]
    for time in range(0, total_ms, frame_ms):
        frame = Image.new("RGBA", size, scene["matte"])
        for layer, images, ends in layers:
            elapsed = time
            if layer.get("cycles"):
                elapsed = time * layer["cycles"] * ends[-1] // total_ms
            image = images[bisect_right(ends, elapsed % ends[-1])]
            if layer.get("turn_seconds"):
                image = image.rotate(-360 * time / (layer["turn_seconds"] * 1000), resample=Image.Resampling.BICUBIC)
            xy = layer["x"], layer["y"]
            frame.alpha_composite(image, xy)
            if layer.get("flow"):
                highlights = Image.new("RGBA", size)
                pen = ImageDraw.Draw(highlights)
                water_end = layer["flow_height"]
                for xs, ys, length in streaks:
                    x = round(xy[0] + layer["flow_x"] + xs * layer["flow_width"])
                    y = (ys + time * layer["flow_cycles"] / total_ms) % 1 * water_end
                    end = min(water_end, y + image.height * (.018 + .052 * length))
                    if end > y:
                        pen.line((x, xy[1] + y, x, xy[1] + end), fill=(148, 211, 217, 46))
                frame.alpha_composite(highlights)
        yield frame.convert("RGB"), frame_ms


def output_size(scene, width):
    return width, round(width * scene["height"] / scene["width"])


def main():
    directory=ROOT/"themes/beavers"
    config=tomllib.loads((directory/"theme.toml").read_text())
    scene=config["scene"]
    if scene["mode"]=="images":
        print("Using prepared scene images.")
        return
    size=output_size(scene,scene["gif_width"])
    with TemporaryDirectory(dir=directory) as temporary:
        temporary=Path(temporary)

        def frames():
            for index,(frame,duration) in enumerate(compose_frames(config,directory)):
                if index==0:
                    frame.resize(output_size(scene,scene["png_width"]),NEAREST).save(temporary/"scene.png")
                yield frame.resize(size,NEAREST),duration

        save_gif(frames(),temporary/"scene.gif",size,colors=95)
        (temporary/"scene.png").replace(directory/scene["png"])
        (temporary/"scene.gif").replace(directory/scene["gif"])

if __name__=="__main__":
    main()
