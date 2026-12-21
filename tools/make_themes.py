"""Generate the original artwork for the two bundled packs."""
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path
import random
import sys

from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from render import save_gif

FONT = ROOT / "fonts/DejaVuSans-Bold.ttf"
MONO = ROOT / "fonts/DejaVuSansMono.ttf"


def put(draw, point, text, size, color, mono=False):
    draw.text(point, text, font=ImageFont.truetype(MONO if mono else FONT, size), fill=color)


def backdrop(size, base, aura, point, spread):
    miniature = (size[0]//4, size[1]//4)
    colors = []
    for y in range(miniature[1]):
        for x in range(miniature[0]):
            glow = max(0, 1-hypot(x*4-point[0], y*4-point[1])/spread)**2
            colors.append(tuple(round(value+light*glow) for value,light in zip(base,aura)))
    image = Image.new("RGB",miniature)
    image.putdata(colors)
    return image.resize(size,Image.Resampling.BICUBIC)


def orbital():
    image = backdrop((940,480),(6,13,28),(16,44,77),(690,166),480)
    draw = ImageDraw.Draw(image)
    rng = random.Random(183)
    for _ in range(240):
        x,y = rng.randrange(18,922),rng.randrange(18,310)
        intensity = rng.randrange(45,133)
        if x < 475:
            intensity //= 2
        draw.point((x,y),fill=(intensity//2,intensity*3//4,intensity))
        if intensity > 120:
            draw.point((x+1,y),fill="#294867")

    cx,cy,radius = 693,162,136
    planet = Image.new("RGBA",(radius*2+1,radius*2+1))
    pixels=[]
    for y in range(-radius,radius+1):
        for x in range(-radius,radius+1):
            d=(x*x+y*y)/(radius*radius)
            if d > 1:
                pixels.append((0,0,0,0))
                continue
            z=sqrt(1-d)
            sun=max(.04,(-.63*x-.38*y)/radius+.36*z)
            ridge = sin((y+.22*x)/6+sin(x/19)*1.3)+.45*sin(x/12+y/5)
            cloud = max(0,ridge-.35)
            outline = (1-z)**3
            colors=(9+30*sun+14*cloud, 29+62*sun+30*cloud, 62+85*sun+40*cloud)
            colors=tuple(min(255,round(value+boost*outline+rng.random()*5)) for value,boost in zip(colors,(23,46,74)))
            pixels.append((*colors,255))
    planet.putdata(pixels)

    def coordinates(phase, scale=1):
        x,y=206*cos(phase)*scale,71*sin(phase)*scale
        return cx+.92*x+.39*y, cy-.39*x+.92*y

    for scale,color in ((1.24,"#172c45"),(1.0,"#487fa0"),(.83,"#203b59")):
        draw.line([coordinates(i*pi/90,scale) for i in range(181)],fill=color,width=1)
    image.paste(planet,(cx-radius,cy-radius),planet)
    draw = ImageDraw.Draw(image)
    draw.line([coordinates(i*pi/90) for i in range(91)],fill="#6bbae5",width=2)
    draw.line([coordinates(i*pi/90,1.24) for i in range(91)],fill="#294965",width=1)
    draw.line((28,32,28,294),fill="#24405d",width=1)
    draw.line((28,32,140,32),fill="#6ae7fc",width=2)
    draw.line((44,205,381,205),fill="#26445f",width=1)
    draw.line((44,205,115,205),fill="#6ae7fc",width=2)
    put(draw,(44,64),"ORBITAL",60,"#ecf7ff")
    put(draw,(44,124),"OPS",60,"#6ae7fc")
    put(draw,(44,230),"GITHUB CONTRIBUTION TELEMETRY",15,"#a4bfd6",mono=True)
    for x in (36,333,630):
        draw.rounded_rectangle((x,322,x+274,442),radius=13,fill="#0b1930",outline="#2a4a69",width=2)
        draw.line((x+21,323,x+71,323),fill="#68d9f3",width=2)
        draw.line((x+21,374,x+249,374),fill="#243d55",width=1)
    draw.line((36,460,904,460),fill="#18324d",width=1)

    for index in range(24):
        frame=image.copy()
        overlay=Image.new("RGBA",image.size)
        effect=ImageDraw.Draw(overlay)
        phase=2*pi*index/24
        x,y=coordinates(phase)
        for radius,alpha in ((18,18),(11,34),(7,75)):
            effect.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(106,231,252,alpha))
        frame.paste(overlay,(0,0),overlay)
        mark=ImageDraw.Draw(frame)
        mark.ellipse((x-4,y-4,x+4,y+4),fill="#baf8ff",outline="#6ae7fc",width=2)
        mark.line((x-11,y,x-5,y),fill="#94cbe5",width=1)
        mark.line((x+5,y,x+11,y),fill="#94cbe5",width=1)
        yield frame,90


def silicon():
    image=backdrop((880,500),(13,14,13),(45,32,10),(238,255),440)
    rng=random.Random(384)
    draw=ImageDraw.Draw(image)
    for y in range(152,447,10):
        for x in range(30,436,10):
            if rng.randrange(5):
                draw.point((x,y),fill="#342b1e")
    put(draw,(43,30),"SILICON LAB",48,"#ffdfaa")
    put(draw,(45,92),"GITHUB CONTRIBUTION COUNTER",15,"#bca98d",mono=True)
    draw.line((45,129,836,129),fill="#5d4630",width=2)
    draw.line((45,129,196,129),fill="#cb8a4b",width=3)
    traces=[]
    for i in range(10):
        sy=213+i*13
        approach=133-i*6
        end_y=165+i*28
        for sign in (-1,1):
            if sign<0:
                points=[(159,sy),(approach,sy),(approach-18,end_y),(34,end_y)]
            else:
                points=[(323,sy),(473-approach,sy),(482-approach,end_y),(434,end_y)]
            draw.line(points,fill="#684829",width=2)
            draw.ellipse((points[-1][0]-3,end_y-3,points[-1][0]+3,end_y+3),outline="#a27949",width=1)
            traces.append(points)
    draw.rounded_rectangle((149,185,334,380),radius=13,fill="#0d0e0c",outline="#422c19",width=3)
    for i in range(10):
        yy=209+i*15
        draw.rectangle((148,yy,169,yy+5),fill="#bc8750")
        draw.rectangle((312,yy,334,yy+5),fill="#bc8750")
    draw.rounded_rectangle((168,200,314,366),radius=8, fill="#493522",outline="#e0aa68",width=2)
    draw.rounded_rectangle((174,206,308,360),radius=6,fill="#181b16",outline="#74502b",width=2)
    draw.rectangle((188,220,294,346),fill="#101e18",outline="#597557",width=2)
    for row in range(8):
        for column in range(7):
            x=198+column*13
            y=231+row*14
            color=("#335b46","#497253","#6a9467","#263f33")[rng.randrange(4)]
            draw.rectangle((x,y,x+8,y+8),fill=color)
            draw.point((x+2,y+2),fill="#9db78d")
    draw.ellipse((181,212,185,216),fill="#ad7e4c")
    draw.ellipse((297,351,301,355),fill="#ad7e4c")
    for center in (189,282,375):
        draw.rounded_rectangle((465,center-35,843,center+35),radius=8,fill="#1b1913",outline="#654a2e",width=2)
        draw.rectangle((465,center-18,468,center+18),fill="#9be6b2")
    draw.line((45,452,836,452),fill="#5d4630",width=2)

    for index in range(24):
        frame=image.copy()
        mark=ImageDraw.Draw(frame)
        for n in range(5):
            trace=traces[(n*4+2)%len(traces)]
            position=(index/24+n*.19)%1*3
            step=int(position)
            ratio=position-step
            x,y=[round(a+(b-a)*ratio) for a,b in zip(trace[step],trace[step+1])]
            mark.ellipse((x-3,y-3,x+3,y+3),fill="#45654b")
            mark.ellipse((x-1,y-1,x+1,y+1),fill="#b8f5c9")
        for slot in range(5):
            col=(index+slot*3)%7
            row=(index*3+slot)%8
            x,y=198+col*13,231+row*14
            mark.rectangle((x+1,y+1,x+7,y+6),fill="#a9f0c3")
        yield frame,90


if __name__=="__main__":
    for key,frames in (("orbital",orbital),("silicon",silicon)):
        path=ROOT/"themes"/key
        first=next(frames())[0]
        first.save(path/"background.png",optimize=True)
        save_gif(frames(),path/"background.gif",first.size)
