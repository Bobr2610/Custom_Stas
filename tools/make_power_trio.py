"""Draw the Power Trio pixel sprites, stage and seamless 96 BPM loop."""

from math import sin, cos, pi
from pathlib import Path
from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parents[1] / "themes" / "power-trio"
INK, WHITE, GOLD = "#100c24", "#fff4d8", "#ffcb56"
SKIN, SHADE = "#ffc092", "#c56669"
MINT, PINK = "#54ffda", "#ff619d"
BLUE, PURPLE = "#373370", "#7251ac"


def frame(i):
    t = i * pi / 16
    beat = 4 * t
    img = Image.new("RGB", (560, 280), INK)
    d = ImageDraw.Draw(img)

    def rect(x, y, w, h, c):
        d.rectangle((x, y, x + w - 1, y + h - 1), c)

    def oval(x, y, w, h, c, edge=INK, n=2):
        d.ellipse((x - w, y - h, x + w, y + h), c, edge, n)

    def line(a, b, c, w=1):
        d.line((a, b), c, w)

    def poly(points, c, edge=INK):
        d.polygon(points, c)
        if edge:
            d.line(points + [points[0]], edge, 2, joint="curve")

    def limb(a, b, c, w):
        line(a, b, INK, w + 4)
        line(a, b, c, w)

    layers = {}

    def layer(name):
        nonlocal img, d
        img = Image.new("RGBA", (560, 280))
        d = ImageDraw.Draw(img)
        layers[name] = img

    layer("stage")
    # Back wall and side returns seen from the control room.
    rect(0, 0, 560, 280, "#211c22")
    for x in range(94, 466, 5):
        rect(x, 51, 4, 111, "#694535")
        rect(x, 51, 1, 111, "#96654a")
    for x in range(104, 460, 62):
        rect(x, 63, 43, 82, "#412a23")
        rect(x, 61, 42, 81, "#17161c")
        rect(x + 2, 63, 38, 76, "#28262b")
        for a in range(4, 40, 4):
            rect(x + a, 64, 2, 74, "#363236")
    for side in (-1, 1):

        def wall(u, y):
            return 280 + side * u, y

        poly(
            [wall(186, 51), wall(280, 5), wall(280, 201), wall(186, 162)],
            "#432d27",
            None,
        )
        for u in range(188, 280, 6):
            line(
                wall(u, 51 - (u - 186) // 2),
                wall(u, 162 + (u - 186) * 2 // 5),
                "#734831",
                2,
            )
        for a, b in [(192, 219), (225, 271)]:
            poly(
                [
                    wall(a, 60 - (a - 186) * 2 // 5),
                    wall(b, 60 - (b - 186) * 2 // 5),
                    wall(b, 144 + (b - 186) // 3),
                    wall(a, 144 + (a - 186) // 3),
                ],
                "#201e25",
            )
        line(wall(186, 51), wall(280, 5), "#c68b59", 2)
        line(wall(186, 162), wall(280, 201), "#100f14", 5)
    rect(94, 50, 372, 3, "#b1805e")
    rect(94, 54, 372, 2, "#f4bd79")
    rect(94, 157, 372, 5, "#20181a")
    for x in (185, 375):
        rect(x - 1, 0, 2, 63, INK)
        oval(x, 65, 6, 6, "#ffcf78")
        poly([(x - 13, 64), (x - 6, 54), (x + 6, 54), (x + 13, 64)], INK)
        rect(x - 11, 64, 23, 2, WHITE)
    # Floorboards converge behind the band.
    poly(
        [(94, 162), (466, 162), (560, 201), (560, 280), (0, 280), (0, 201)],
        "#53382e",
        None,
    )
    for x in range(96, 466, 23):
        line((x, 162), (280 + 3 * (x - 280), 279), "#342426")
    for y in (166, 173, 184, 199, 220, 249):
        pad = max(0, 94 - (y - 162) * 94 // 39)
        rect(pad, y, 560 - 2 * pad, 1, "#302428")
        rect(pad, y + 1, 560 - 2 * pad, 1, "#77503a")
    for x in (35, 473):
        oval(x + 26, 202, 34, 4, "#211a1b")
        rect(x, 127, 52, 75, INK)
        rect(x + 2, 129, 48, 70, "#393438")
        rect(x + 4, 131, 44, 5, "#b18c60")
        for u in range(8, 47, 5):
            rect(x + u, 132, 3, 3, INK)
        for y in (153, 183):
            rect(x + 4, y - 14, 44, 28, "#181820")
            for u in (15, 37):
                oval(x + u, y, 10, 10, "#292730")
                oval(x + u, y, 5, 5, "#16171c")
    for inset, c in [
        (0, "#392127"),
        (3, "#ae7a51"),
        (5, "#522b30"),
        (10, "#8d5741"),
        (11, "#602f31"),
    ]:
        poly(
            [
                (84 + inset, 205 + inset // 2),
                (476 - inset, 205 + inset // 2),
                (548 - inset, 262 - inset // 2),
                (12 + inset, 262 - inset // 2),
            ],
            c,
            None,
        )
    for x in (280, 448):
        oval(x, 248, 65, 5, "#180f18")
        d.arc((x - 65, 236, x + 24, 259), 15, 182, INK, 2)

    skin = "#c98763"
    light = "#ffca91"
    shadow = "#794039"
    denim = "#222635"
    rim = "#617084"
    steel = "#a0a3ab"

    def shape(x, y, s, points, color):
        poly([(x + s * a, y + b) for a, b in points], color, None)

    def head(x, y, s, style):
        def patch(points, c):
            shape(x, y, s, points, c)

        hair = ["#23191a", "#171518", "#42241b"][style]
        sheen = ["#75503a", "#50342a", "#aa6338"][style]
        patch(
            [
                (-9, -7),
                (0, -13),
                (8, -9),
                (10, -1),
                (9, 2),
                (11, 5),
                (9, 6),
                (8, 11),
                (3, 12),
                (1, 17),
                (-8, 15),
                (-5, 5),
            ],
            shadow,
        )
        patch(
            [
                (-1, -6),
                (8, -6),
                (9, -1),
                (7, 0),
                (10, 4),
                (8, 5),
                (7, 9),
                (3, 9),
                (0, 5),
                (-2, 1),
            ],
            skin,
        )
        patch([(6, 0), (10, 4), (7, 3)], light)
        patch([(1, -2), (8, -2), (6, 0), (2, -1)], INK)
        patch([(2, 1), (6, 1), (4, 3)], light)
        patch([(4, 6), (8, 6), (6, 7)], INK)
        if style != 2:
            patch([(-1, 2), (4, 8), (8, 8), (7, 12), (3, 12), (-2, 8)], "#43302b")
        patch(
            [
                (-11, 7),
                (-12, -5),
                (-7, -12),
                (2, -14),
                (9, -11),
                (12, -7),
                (8, -4),
                (4, -6),
                (-1, 0),
                (-4, -1),
                (-6, 7),
            ],
            hair,
        )
        if style != 1:
            patch(
                [
                    (-11, -6),
                    (-5, -9),
                    (1, -5),
                    (-2, 7),
                    (-6, 21),
                    (-8, 13),
                    (-16, 21),
                    (-13, 10),
                    (-19, 15),
                    (-13, 3),
                ],
                hair,
            )
            patch([(1, -9), (10, -7), (12, 4), (8, -1), (9, 6), (5, -4)], hair)
            for a in range(3):
                patch(
                    [
                        (-12 + a * 3, -3),
                        (-10 + a * 3, -6),
                        (-11 + a * 3, 5),
                        (-16 + a * 3, 15),
                    ],
                    sheen,
                )
        patch([(-11, -6), (-5, -12), (4, -13), (-4, -10)], sheen)
        patch([(1, -13), (9, -11), (12, -7), (6, -10)], "#eda963")

    layer("drummer-body")
    shape(85, 88, 1, [(-24, 43), (-21, 6), (-6, -1), (7, -1), (21, 6), (24, 43)], INK)
    shape(85, 88, 1, [(-6, 1), (7, 1), (2, 12)], skin)
    layer("drummer")
    head(85, 76 + round(2 * cos(beat)), 1, 1)
    layer("stands")
    for s in (-1, 1):
        x = 85 + s * 54
        limb((x, 108), (x, 198), steel, 2)
        for a in (-1, 1):
            line((x, 176), (x + 14 * a, 198), steel, 2)
        oval(x, 109, 23, 3, "#aa6935", INK, 1)
        oval(x, 108, 20, 1, "#f2bd67", "#f2bd67", 1)
        rect(x - 2, 104, 5, 4, "#be9155")
        rect(x, 101, 1, 5, steel)
    for s in (-1, 1):
        layer("arm" + str(s))
        hit = s * cos(beat)
        hand = (85 + s * 36, round(104 + 11 * hit))
        elbow = (85 + s * 28, round(118 + 3 * hit))
        limb((85 + s * 18, 99), elbow, shadow, 8)
        line((85 + s * 20, 98), elbow, skin, 5)
        limb(elbow, hand, skin, 6)
        line((elbow[0] + s * 3, elbow[1]), hand, light, 2)
        line(hand, (85 + s * round(15 + 4 * hit), round(97 + 31 * hit)), light, 2)
        oval(*hand, 4, 5, skin, shadow, 1)

    layer("kit")
    for s in (-1, 1):
        for x, y, w in [(85 + s * 41, 143, 17), (85 + s * 17, 126, 15)]:
            rect(x - w, y, w * 2, 28, INK)
            rect(x - w + 2, y, w * 2 - 4, 25, "#702e21")
            rect(x - w + 6, y, 6, 25, "#ab5133")
            for a in (-w + 3, 0, w - 4):
                rect(x + a, y, 2, 25, steel)
            oval(x, y + 24, w, 3, "#373137", steel, 1)
            oval(x, y, w, 4, "#49444a", steel, 2)
    oval(85, 171, 38, 38, "#7f482d")
    oval(85, 171, 34, 34, INK, steel, 2)
    oval(85, 171, 30, 30, "#1b1b20", "#34313a", 1)
    for j in range(10):
        a = j * pi / 5
        rect(84 + round(35 * cos(a)), 170 + round(35 * sin(a)), 3, 3, WHITE)
    oval(102, 188, 5, 5, INK, "#38383d", 1)

    for x, s, c, style, name in [
        (240, 1, "#ba6331", 0, "guitar"),
        (408, -1, "#28746e", 2, "bass"),
    ]:

        def p(a, b):
            return x + s * a, b

        def piece(points, col):
            shape(x, 0, s, points, col)

        layer(name + "-body")
        for side in (-1, 1):
            u = x + side * 28
            k = x + side * 19
            limb((x + side * 9, 146), (k, 181), denim, 14)
            limb((k, 178), (u, 216), denim, 11)
            line((x + side * 16, 152), (k + side * 5, 180), rim, 2)
            line((k + side * 5, 181), (u + side * 4, 207), "#46546a", 2)
            for y in (175, 180, 207, 211):
                a = k if y < 190 else u
                line((a - 5, y), (a + 5, y - 3), INK, 2)
            oval(u + 4 * side, 220, 12, 5, "#201b1a")
            rect(u + 4 * side - 11, 223, 23, 2, "#906f54")
        piece(
            [
                (-24, 92),
                (-5, 81),
                (6, 82),
                (22, 91),
                (16, 118),
                (20, 151),
                (-19, 152),
                (-16, 119),
            ],
            "#14151a",
        )
        piece(
            [
                (-18, 91),
                (-7, 84),
                (0, 92),
                (8, 84),
                (19, 92),
                (12, 113),
                (16, 136),
                (-12, 140),
                (-14, 110),
            ],
            "#303036" if style == 0 else "#553134",
        )
        piece([(-10, 85), (-3, 82), (6, 83), (2, 95)], skin)
        piece([(-23, 94), (-17, 88), (-11, 87), (-15, 100), (-8, 118)], "#53515a")
        piece([(16, 90), (22, 92), (14, 120), (9, 123)], "#79757a")
        line(p(-17, 88), p(10, 142), "#100f11", 6)
        line(p(-19, 89), p(8, 142), "#805333", 1)
        layer(name + "-head")
        head(
            x - (4 if style == 0 else 0) + round(2 * sin(beat / 2)),
            69 + round(2 * cos(beat) * s),
            s,
            style,
        )
        layer(name + "-instrument")
        # Double cutaway, rosewood fretboard and tuning machines.
        piece(
            [
                (-36, 146),
                (-30, 138),
                (-22, 137),
                (-12, 139),
                (1, 128),
                (13, 126),
                (9, 133),
                (11, 138),
                (21, 142),
                (14, 146),
                (10, 154),
                (-2, 159),
                (-9, 169),
                (-24, 172),
                (-35, 165),
                (-38, 156),
            ],
            INK,
        )
        piece(
            [
                (-34, 147),
                (-29, 140),
                (-12, 142),
                (3, 130),
                (9, 129),
                (6, 137),
                (16, 143),
                (9, 146),
                (5, 154),
                (-5, 157),
                (-12, 167),
                (-24, 169),
                (-34, 164),
                (-36, 156),
            ],
            c,
        )
        piece([(-34, 148), (-27, 142), (-18, 144), (-30, 148), (-35, 157)], "#e5b678")
        piece(
            [(-10, 145), (1, 135), (5, 139), (13, 144), (0, 154), (-11, 160)], "#dcc9a3"
        )
        limb(p(-3, 148), p(62, 115), "#392622", 6)
        piece([(58, 113), (73, 103), (79, 106), (72, 113), (61, 118)], "#bd8953")
        for j in range(5):
            oval(*p(60 + j * 3, 111 - j * 2), 1, 2, steel, steel, 1)
        for j in range(13):
            a = 6 + j * 4
            b = round(143 - a * 0.5)
            line(p(a, b), p(a + 3, b + 6), steel)
        for j in range(2):
            line(p(-8, 150 + j * 2), p(64, 113 + j * 2), "#d3b792")
        oval(*p(-22, 156), 15, 10, "#211d20", "#99704c", 1)
        for j in range(3):
            oval(*p(2 - j * 5, 155 + j * 3), 2, 2, INK, steel, 1)
        layer(name + "-hands")
        a = 42 + round(5 * sin(beat / 2))
        hand = p(a, round(150 - a * 0.5))
        elbow = p(27, 128)
        limb(p(17, 96), elbow, shadow, 8)
        limb(p(17, 96), p(22, 111), denim, 12)
        limb(elbow, hand, skin, 6)
        oval(*hand, 4, 5, skin, shadow, 1)
        for j in range(3):
            line(p(a - 3 + j * 2, hand[1] - 4), p(a - 2 + j * 2, hand[1]), light)
        elbow = p(-31, 120)
        hand = p(1, 141 + round(6 * sin(beat) * s))
        limb(p(-20, 97), elbow, skin, 9)
        limb(p(-19, 95), p(-26, 110), denim, 13)
        limb(elbow, hand, skin, 7)
        line(p(-32, 118), p(-5, hand[1] - 5), light, 2)
        oval(*hand, 5, 4, skin, shadow, 1)
        line(p(-9, hand[1] - 2), p(-3, hand[1] - 9), INK, 4)

    layer("studio-mic")
    limb((184, 221), (184, 109), steel, 2)
    for a in (-17, 17):
        line((184, 205), (184 + a, 224), INK, 3)
    limb((169, 123), (267, 86), "#827e78", 2)
    line((267, 85), (267, 93), INK, 3)
    rect(262, 61, 11, 26, INK)
    rect(264, 63, 7, 21, "#a18c72")
    for y in range(64, 75, 2):
        rect(264, y, 7, 1, "#423d39")
    rect(261, 80, 13, 3, INK)
    oval(254, 73, 9, 12, "#272427", INK, 2)
    for y in range(67, 81, 2):
        rect(250, y, 9, 1, "#403d40")
    line((254, 85), (262, 90), INK, 2)
    layer("hud")
    for x, c in [(100, GOLD), (280, "#e19562"), (460, "#8ac9c0")]:
        rect(x - 86, 11, 173, 30, INK)
        rect(x - 84, 39, 169, 2, c)
        poly([(x - 5, 42), (x + 5, 42), (x, 47)], c, None)
    layer("glass")
    for x in (20, 33, 302):
        poly(
            [(x + 45, 5), (x + 50, 5), (x, 103), (x - 5, 103)],
            (220, 242, 255, 18),
            None,
        )
    poly(
        [(540, 40), (555, 10), (555, 105), (474, 269), (433, 269)],
        (222, 239, 255, 13),
        None,
    )
    for j, c in enumerate(
        ["#100e10", "#312522", "#765139", "#46342c", "#171518", "#121317"]
    ):
        d.rectangle((j, j, 559 - j, 279 - j), outline=c)
    rect(6, 270, 548, 4, "#573f33")
    rect(6, 270, 548, 1, "#996948")
    # Recessed metal jamb with a narrow wood lip around the glass.
    trim = Image.new("RGBA", (588, 308))
    edge = ImageDraw.Draw(trim)
    colors = (
        "#07080a",
        "#101013",
        "#39393d",
        "#26262a",
        "#222226",
        "#1c1c20",
        "#141417",
        "#0c0c10",
        "#100e10",
        "#815335",
        "#69432f",
        "#503324",
        "#221919",
        "#121215",
    )
    for j, color in enumerate(colors):
        edge.rectangle((j, j, 587 - j, 307 - j), outline=color)
    edge.line((10, 296, 577, 296), fill="#a06b45")
    layers["window-frame"] = trim
    return layers


FOAM_DEPTH = 28


def acoustic_foam(window):
    """Two rows of charcoal pyramids lit from above and left."""
    step = 14
    w, h = (n + 2 * FOAM_DEPTH for n in window)
    foam = Image.new("RGBA", (w, h))
    draw = ImageDraw.Draw(foam)
    for y in range(0, h, step):
        for x in range(0, w, step):
            if FOAM_DEPTH <= x < w - FOAM_DEPTH and FOAM_DEPTH <= y < h - FOAM_DEPTH:
                continue
            peak = (x + 6, y + 6)
            corners = [(x, y), (x + 13, y), (x + 13, y + 13), (x, y + 13)]
            for j, shade in enumerate(("#39393e", "#17171b", "#0c0c10", "#28292e")):
                draw.polygon([corners[j], corners[(j + 1) % 4], peak], shade)
            draw.line((x + 1, y + 1, *peak), "#48484d")
            draw.line((*peak, x + 12, y + 12), "#121216")
    return foam


def build():
    # Keep transparent sprite strips cropped to each part's motion bounds.
    import json
    from PIL import ImageChops

    folder = OUT / "layers"
    folder.mkdir(parents=True, exist_ok=True)
    frames = [frame(i) for i in range(32)]
    foam = acoustic_foam(frames[0]["window-frame"].size)
    foam.save(folder / "acoustic-foam.png")
    manifest = {"acoustic-foam": [0, 0, foam.width, 1]}
    for key in list(frames[0]):
        parts = [f.pop(key) for f in frames]
        boxes = [p.getbbox() for p in parts]
        bounds = tuple(
            fn(b[j] for b in boxes) for j, fn in enumerate((min, min, max, max))
        )
        if all(
            ImageChops.difference(p, parts[0]).getbbox(alpha_only=False) is None
            for p in parts
        ):
            parts = parts[:1]
        width = bounds[2] - bounds[0]
        strip = Image.new("RGBA", (width * len(parts), bounds[3] - bounds[1]))
        for i, p in enumerate(parts):
            strip.paste(p.crop(bounds), (i * width, 0))
        strip.save(folder / (key + ".png"))
        x, y = bounds[:2]
        if key not in {"stage", "glass", "hud", "window-frame"}:
            x += 40
            y += 24
        if key != "window-frame":
            x += 14
            y += 14
        manifest[key] = [x + FOAM_DEPTH, y + FOAM_DEPTH, width, len(parts)]
    (folder / "layout.json").write_text(json.dumps(manifest, indent=2) + "\n", newline="\n")


def assemble():
    import json

    folder = OUT / "layers"
    layout = json.loads((folder / "layout.json").read_text())
    sprites = {k: Image.open(folder / (k + ".png")).convert("RGBA") for k in layout}
    frames = []
    for i in range(32):
        canvas = Image.new("RGBA", sprites["acoustic-foam"].size)
        for key, (x, y, w, count) in layout.items():
            src = sprites[key]
            left = (i % count) * w
            canvas.alpha_composite(src.crop((left, 0, left + w, src.height)), (x, y))
        frames.append(canvas.convert("RGB"))
    frames[0].resize(
        (canvas.width * 2, canvas.height * 2), Image.Resampling.NEAREST
    ).save(OUT / "background.png")
    frames[0].save(
        OUT / "background.gif",
        save_all=True,
        append_images=frames[1:],
        duration=[10 * (round((i + 1) * 250 / 32) - round(i * 250 / 32)) for i in range(32)],
        loop=0,
        optimize=False,
    )


if __name__ == "__main__":
    import sys

    if "--redraw" in sys.argv:
        build()
    assemble()
