"""Render GitHub statistics with a configurable visual theme."""
from argparse import ArgumentParser
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import tomllib
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image, ImageChops, ImageColor, ImageDraw, ImageFont, GifImagePlugin

import beavers

ROOT = Path(__file__).resolve().parent
THEMES = ROOT / "themes"
KEYS = ("total", "current", "longest")
NAME = re.compile(r"[a-z0-9][a-z0-9-]*\Z")


def names():
    return sorted(path.parent.name for path in THEMES.glob("*/theme.toml") if NAME.fullmatch(path.parent.name))


def read_toml(path):
    with path.open("rb") as file:
        return tomllib.load(file)


@lru_cache(maxsize=4)
def request_json(url, accept):
    request = Request(url, headers={"Accept": accept, "User-Agent": "IT-Contribution-Counter"})
    with urlopen(request, timeout=12) as response:
        return json.load(response)


def stats(login, cached, first_metric):
    url = "https://streak-stats.demolab.com/?" + urlencode({"user": login, "type": "json"})
    try:
        data = request_json(url, "application/json")
        total = data["totalContributions"]
        if first_metric == "public_commits":
            query = urlencode({"q": f"author:{login} is:public", "per_page": 1})
            result = request_json("https://api.github.com/search/commits?" + query, "application/vnd.github+json")
            if result.get("incomplete_results"):
                raise ValueError("GitHub returned an incomplete commit count.")
            total = result["total_count"]
        return checked([total, data["currentStreak"]["length"], data["longestStreak"]["length"]])
    except (OSError, URLError, ValueError, TypeError, KeyError) as error:
        if cached is None:
            raise SystemExit(f"Stats unavailable and no saved values: {error}") from error
        print(f"Stats unavailable, using saved values: {error}")
        return checked(cached)


def checked(values):
    if len(values) != 3 or any(type(value) is not int or value < 0 for value in values):
        raise ValueError("Expected three nonnegative integers for total, current and longest.")
    return list(values)


def overlay(config, directory, values, size, visible=KEYS):
    canvas = Image.new("RGBA", size)
    draw = ImageDraw.Draw(canvas)
    sx, sy = size[0] / config["width"], size[1] / config["height"]
    outline = {
        "stroke_width": round(config.get("outline_width", 0) * sy),
        "stroke_fill": config.get("outline_color", config["matte"]),
    }
    for key, value in zip(KEYS, values):
        if key not in visible:
            continue
        layout = config["stats"][key]
        label_font = ImageFont.truetype(directory / config["label_font"], max(1, round(layout["label_size"] * sy)))
        draw.text((round(layout["label_x"]*sx), round(layout["label_y"]*sy)), layout["label"], anchor=layout.get("label_anchor", "lm"), font=label_font, fill=config["label_color"], **outline)
        text = f"{value:,}"
        unit = layout.get("unit", "")
        if unit == "days" and value == 1:
            unit = "day"
        font_size = max(1, round(layout["size"]*sy))
        while True:
            font = ImageFont.truetype(directory / config["font"], font_size)
            unit_font = ImageFont.truetype(directory / config["label_font"], max(1, round(font_size*.39)))
            space = round(font_size*.19) if unit else 0
            value_width = draw.textlength(text, font=font)
            unit_width = draw.textlength(unit, font=unit_font)
            total_width = value_width + space + unit_width
            if total_width <= layout["max_width"]*sx or font_size == 1:
                break
            font_size -= 1
        x, y = round(layout["x"]*sx), round(layout["y"]*sy)
        if layout.get("anchor") == "rm":
            x -= round(total_width)
        elif layout.get("anchor") == "mm":
            x -= round(total_width / 2)
        draw.text((x, y), text, anchor="lm", font=font, fill=config["number_color"], **outline)
        if unit:
            draw.text((x+value_width+space, y+round(font_size*.14)), unit, anchor="lm", font=unit_font, fill=config["accent"], **outline)
    box = canvas.getbbox()
    return (canvas.crop(box), box[:2]) if box else None


def compose(source, artwork, matte):
    frame = Image.new("RGBA", source.size, matte)
    frame.alpha_composite(source.convert("RGBA"))
    if artwork is not None:
        frame.alpha_composite(*artwork)
    return frame.convert("RGB")


def save_gif(frames, output, size, colors=191, palette_seed=None):
    """Write cropped GIF updates without retaining a full animation in memory."""
    previous = None
    with output.open("wb") as file:
        for rgb, duration in frames:
            if previous is None:
                palette = (palette_seed if palette_seed is not None else rgb).quantize(colors=colors, dither=Image.Dither.NONE)
                entries = palette.getpalette()[:colors*3] + palette.getpalette()[:3]*(256-colors)
                palette.putpalette(entries)
            indexed = rgb.quantize(palette=palette, dither=Image.Dither.NONE)
            plane = Image.frombytes("L", size, indexed.tobytes()).point([i if i < colors else 0 for i in range(256)])
            box = (0, 0, *size)
            options = {}
            if previous is None:
                pixels = plane
            else:
                delta = ImageChops.difference(previous, plane)
                box = delta.getbbox() or (0, 0, 1, 1)
                pixels = plane.crop(box)
                pixels.paste(255, mask=delta.crop(box).point([255] + [0]*255))
                options["transparency"] = 255
            patch = Image.frombytes("P", pixels.size, pixels.tobytes())
            patch.putpalette(entries)
            if previous is None:
                header, _ = GifImagePlugin.getheader(patch, info={"loop": 0, "optimize": False})
                file.writelines(header)
            file.writelines(GifImagePlugin.getdata(patch, offset=box[:2], duration=duration, **options))
            previous = plane
        file.write(b";")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--theme", action="append", help="Folder from themes/. Repeat to render more than one pack.")
    parser.add_argument("--list", action="store_true", help="List installed packs")
    parser.add_argument("--output", type=Path, default=ROOT)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--values", type=int, nargs=3, metavar=("TOTAL", "CURRENT", "LONGEST"))
    source.add_argument("--user", help="Fetch GitHub stats for this login")
    args = parser.parse_args()
    available = names()
    if args.list:
        print("\n".join(available))
        return
    if args.values is None and not args.user:
        parser.error("Pass --values or --user.")
    themes = list(dict.fromkeys(args.theme or [read_toml(ROOT/"theme.toml")["active"]]))
    for theme in themes:
        if theme not in available:
            parser.error(f"Unknown theme {theme!r}. Available: {', '.join(available)}")
    output = args.output.resolve()
    for theme in themes:
        target = output/theme if len(themes)>1 else output
        render_theme(theme, target, args)


def render_theme(theme, output, args):
    directory = THEMES / theme
    config_path = directory/"theme.toml"
    config = read_toml(config_path)
    output.mkdir(parents=True, exist_ok=True)
    state_path = output / ".counter-state.json"
    try:
        old = json.loads(state_path.read_text())
    except (OSError, ValueError):
        old = {}
    saved = old.get("values")
    first_metric = config.get("first_metric", "contributions")
    if args.user and old.get("user") == args.user and old.get("first_metric", "contributions") == first_metric:
        cached = saved
    else:
        cached = None
    values = stats(args.user, cached, first_metric) if args.user else checked(args.values)
    is_beaver = config.get("artwork") == "engraved"
    scene = config["scene"] if is_beaver else config
    style = config["style"] if is_beaver else config
    matte = scene["matte"]
    png = directory/scene["png"]
    gif = directory/scene["gif"] if scene.get("gif") else png
    if not gif.is_file():
        gif = png
    fonts = [directory/style["font"]]
    if not is_beaver:
        fonts.append(directory/config["label_font"])
    dependencies = [ROOT/"beavers.py"] if is_beaver else []
    signature = hashlib.sha256(json.dumps([theme, values]).encode())
    for path in (Path(__file__), config_path, png, gif, *fonts, *dependencies):
        signature.update(path.read_bytes())

    def draw_stats(size, visible=KEYS):
        if is_beaver:
            return beavers.artwork(config, directory, values, size)
        return overlay(config, directory, values, size, visible)

    state = {"input": signature.hexdigest(), "values": values, "theme": theme, "user": args.user, "first_metric": first_metric}
    if old == state and all((output/name).is_file() for name in ("counter.png","counter.gif")):
        print("Already rendered.")
        return
    with TemporaryDirectory(dir=output) as name:
        work = Path(name)
        with Image.open(png) as background:
            compose(background, draw_stats(background.size), matte).save(work/"counter.png")
        with Image.open(gif) as background:
            overlays = {}

            def frames():
                elapsed = 0
                for index in range(getattr(background, "n_frames", 1)):
                    background.seek(index)
                    duration = max(20, background.info.get("duration", 100))
                    visible = tuple(key for key in KEYS if config["stats"][key].get("reveal_ms", 0) <= elapsed)
                    if visible not in overlays:
                        overlays[visible] = draw_stats(background.size, visible)
                    yield compose(background, overlays[visible], matte), duration
                    elapsed += duration

            palette = background.getpalette()
            seed = None
            if palette:
                entries = [tuple(palette[i:i+3]) for i in range(0,len(palette),3)]
                keys = ("label_color","number_top","number_body","number_shadow") if is_beaver else ("label_color","number_color","accent")
                accents = [ImageColor.getrgb(style[key])[:3] for key in keys]
                seed = Image.new("RGB",(len(entries)+len(accents)*8,1))
                seed.putdata(entries+[color for color in accents for _ in range(8)])
            save_gif(frames(), work/"counter.gif", background.size, colors=247, palette_seed=seed)
        (work/state_path.name).write_text(json.dumps(state, indent=2)+"\n")
        for name in ("counter.png", "counter.gif", state_path.name):
            (work/name).replace(output/name)
    print(f"Rendered {config['name']}: {values}")


if __name__ == "__main__":
    main()
