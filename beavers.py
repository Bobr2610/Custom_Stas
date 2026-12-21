"""Gold lettering for the wooden beaver panels."""
from PIL import Image, ImageDraw, ImageFont

KEYS = ("total", "current", "longest")

def artwork(config, directory, values, size):
    scene, style = config["scene"], config["style"]
    scale_x = size[0] / scene["width"]
    scale_y = size[1] / scene["height"]
    overlay = Image.new("RGBA", size)
    draw = ImageDraw.Draw(overlay)
    for key, number in zip(KEYS, values):
        layout = config["stats"][key]
        suffix = layout.get("suffix", "")
        if number == 1 and suffix == " days":
            suffix = " day"
        text = f"{number:,}".replace(",", " ") + suffix
        x, y = round(layout["x"] * scale_x), round(layout["y"] * scale_y)
        font_size = max(1, round(layout["size"] * scale_y))
        font = ImageFont.truetype(directory / style["font"], font_size)
        max_width = max(1, round(layout["max_width"] * scale_x))
        while font.getlength(text) > max_width and font_size > 1:
            font_size -= 1
            font = ImageFont.truetype(directory / style["font"], font_size)
        stroke = max(1, round(scale_y))
        draw.text((x, y + stroke), text, font=font, anchor="mm", fill=style["number_shadow"], stroke_width=stroke, stroke_fill=style["number_shadow"])
        draw.text((x, y), text, font=font, anchor="mm", fill=style["number_body"], stroke_width=stroke, stroke_fill=style["number_shadow"])
        shine = Image.new("L", size)
        ImageDraw.Draw(shine).text((x, y), text, font=font, anchor="mm", fill=255)
        shine.paste(0, (0, max(0, y - 1), size[0], size[1]))
        overlay.paste(style["number_top"], (0, 0, *size), shine)
        for caption in ("label", "subtitle"):
            if not layout.get(caption):
                continue
            caption_size = max(1, round(layout[f"{caption}_size"] * scale_y))
            font = ImageFont.truetype(directory / style["font"], caption_size)
            limit = round(layout.get("label_max_width", layout["max_width"]) * scale_x)
            while font.getlength(layout[caption]) > limit and caption_size > 1:
                caption_size -= 1
                font = ImageFont.truetype(directory / style["font"], caption_size)
            caption_y = round(layout[f"{caption}_y"] * scale_y)
            caption_x = round(layout.get("label_x", layout["x"]) * scale_x)
            draw.text((caption_x, caption_y), layout[caption], font=font, anchor="mm",
                      fill=style["label_color"])
    box = overlay.getbbox()
    return overlay.crop(box), box[:2]

