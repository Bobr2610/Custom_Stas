"""Rebuild Launch Loop by moving a camera along an illustrated panorama."""

from math import cos, pi, sin
import json
from random import Random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from make_themes import ROOT, FONT, MONO, save_gif
from make_vehicle_states import flicker

SIZE = (960, 500)
VIEWPORT = SIZE[1]
PERIOD_MS = 12000
FRAME_MS = 100
PAD_Y = 433
SHIP_X = 570


def ease(value):
    value = max(0, min(1, value))
    return (1-cos(pi*value))/2


def altitude(time):
    if time <= 5.2:
        return ease((time-1.3)/3.9)
    if time <= 6.2:
        return 1
    return 1-ease((time-6.2)/4.1)


def flight_time(time):
    return ease((time-1.3)/.65)*(1-ease((time-9.7)/.6))


def camera(poster, time):
    height = poster.height
    y = (height-VIEWPORT-22)*(1-altitude(time)) + height*.065*altitude(time)
    x = (poster.width-SIZE[0])*(.5+.2*sin(time*pi/6)*flight_time(time))
    return poster.transform((SIZE[0], VIEWPORT), Image.Transform.AFFINE,
                            (1, 0, x, 0, 1, y), Image.Resampling.BICUBIC)


def ground(layer, platform, shift, time):
    y = PAD_Y + shift
    if y > VIEWPORT + 30:
        return
    shadow = Image.new("RGBA",layer.size)
    shadow_draw=ImageDraw.Draw(shadow)
    x=SHIP_X-platform.width//2
    shadow_draw.ellipse((x,y-4,x+platform.width,y+44),fill=(34,23,31,135))
    layer.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(10)))
    layer.alpha_composite(platform,(x,y-round(platform.height*.33)))
    dust=max(0,1-abs(time-1.42)/.55,1-abs(time-10.14)/.58)
    if dust:
        mist=Image.new("RGBA",layer.size)
        brush=ImageDraw.Draw(mist)
        for side in (-1,1):
            for i in range(5):
                px=SHIP_X+side*(42+18*i+27*(1-dust))
                brush.ellipse((px-25,y-i*2-8,px+25,y+i*2+8),
                              fill=(232,161,120,round(56*dust)))
        layer.alpha_composite(mist.filter(ImageFilter.GaussianBlur(10)))


def read_vehicle(folder):
    library=folder/"imagegen-vehicle"
    layout=json.loads((library/"states.json").read_text())
    frames = []
    for state in layout["states"]:
        with Image.open(library/state["png"]) as source:
            sprite=source.convert("RGBA")
        count=state["duration_ms"]//FRAME_MS
        powered=state["state"] in {"ignition","ascent","landing"}
        frames.extend(flicker(sprite,index) if powered else sprite for index in range(count))
    if len(frames)*FRAME_MS != PERIOD_MS:
        raise ValueError(f"Vehicle cycle must be {PERIOD_MS} ms.")
    return frames,layout["nozzle_origin"]

def draw_rocket(layer,vehicle,time):
    frames,anchor=vehicle
    flying=flight_time(time)
    x=SHIP_X+round(14*sin(pi*(time-1.3)/4.6)*flying)
    feet_below_nozzle=frames[-1].getbbox()[3]-1-anchor[1]
    nozzle_y=round(PAD_Y-feet_below_nozzle-72*flying+3*sin(time*3)*flying)
    timestamp=round(time*1000)%PERIOD_MS
    sprite=frames[timestamp//FRAME_MS]
    layer.alpha_composite(sprite,(x-anchor[0],nozzle_y-anchor[1]))

def controls(image,time):
    d=ImageDraw.Draw(image)
    if time < 1.3:
        status = "On the pad"
    elif time < 5.2:
        status = "Ascent"
    elif time < 6.2:
        status = "Coast"
    elif time < 10.3:
        status = "Landing"
    else:
        status = "Landed"
    signal = "#9ce5d2" if time >= 10.3 else "#ffa773"
    headline = ImageFont.truetype(FONT, 25)
    compact = ImageFont.truetype(MONO, 15)
    outline = "#0e1828"
    d.text((43,27), "LAUNCH LOOP", font=headline, fill="#ecf6ff", stroke_width=2, stroke_fill=outline)
    d.line((43,67,61,67),fill=outline,width=5)
    d.line((43,67,61,67),fill=signal,width=2)
    d.text((71,58), status.upper(), font=compact, fill=signal, stroke_width=2, stroke_fill=outline)

def still(poster,vehicle,platform,time):
    scene = camera(poster,time).convert("RGBA")
    shift = round(altitude(time)*(poster.height*.9))
    ground(scene,platform,shift,time)
    draw_rocket(scene,vehicle,time)
    image=Image.new("RGB",SIZE,"#0b1322")
    image.paste(scene,(0,0))
    controls(image,time)
    return image


if __name__=="__main__":
    folder=ROOT/"themes/launch-loop"
    with Image.open(folder/"panorama.gif") as panorama:
        poster=panorama.convert("RGB").resize((1008,round(panorama.height*1008/panorama.width)),Image.Resampling.LANCZOS)
    vehicle=read_vehicle(folder)
    with Image.open(folder/"landing-platform.png") as raw:
        platform=raw.convert("RGBA")
        platform=platform.resize((414,round(platform.height*414/platform.width)),Image.Resampling.LANCZOS)
    still(poster,vehicle,platform,10.8).save(folder/"background.png",optimize=True)
    samples = (0, 15, 23, 31, 40, 50, 67, 76, 85, 95, 106)
    palette_seed=Image.new("RGB",(320,166*len(samples)))
    for row,index in enumerate(samples):
        palette_seed.paste(still(poster,vehicle,platform,index/10).resize((320,166),Image.Resampling.BICUBIC),(0,row*166))
    save_gif(((still(poster,vehicle,platform,i/10),FRAME_MS) for i in range(PERIOD_MS//FRAME_MS)),
             folder/"background.gif",SIZE,colors=247,palette_seed=palette_seed)

