"""Align the ImageGen artwork and animate only the exhaust below the nozzle."""
from math import sin, tau
from pathlib import Path
import json

from PIL import GifImagePlugin, Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "themes/launch-loop"
OUT = PACK / "imagegen-vehicle"
SIZE = (192, 330)
NOZZLE = (96, 226)
FRAME_MS = 100
# Nozzle rows were measured on the 540-pixel-wide reference sheet.
STATES = (
    ("standby", "Standby", 0, 10, 383, False),
    ("ignition", "Ignition", 10, 15, 383, True),
    ("ascent", "Powered ascent", 15, 52, 334, True),
    ("coast", "Coast", 52, 82, 855, False),
    ("landing", "Landing burn", 82, 103, 860, True),
    ("touchdown", "Touchdown", 103, 120, 858, False),
)


def align(sheet, index, nozzle_row):
    width, height = sheet.size
    column, row = index % 3, index // 3
    top = row * height // 2
    cell = sheet.crop((column*width//3, top, (column+1)*width//3, (row+1)*height//2))
    bounds = cell.getbbox()
    nozzle = round(nozzle_row*width/540)-top
    assert bounds and bounds[1] < nozzle < bounds[3], (index,bounds,nozzle)
    middle = cell.getchannel("A").crop((0, (bounds[1]+nozzle)//2, cell.width, (bounds[1]+nozzle)//2+2)).getbbox()
    assert middle
    axis = (middle[0]+middle[2])/2
    scale = 200/(nozzle-bounds[1])
    target = Image.new("RGBA",SIZE)
    scaled = cell.resize((round(cell.width*scale),round(cell.height*scale)),Image.Resampling.LANCZOS)
    target.alpha_composite(scaled,(NOZZLE[0]-round(axis*scale),NOZZLE[1]-round(nozzle*scale)))
    assert target.getbbox()[1] >= 22
    return target


def flicker(sprite, frame):
    x,y=NOZZLE
    area=(x-25,y+1,x+25,318)
    flame=sprite.crop(area)
    body=sprite.copy()
    body.paste((0,0,0,0),area)
    length=round(flame.height*(1+.045*sin(tau*frame/7)))
    flame=flame.resize((flame.width,length),Image.Resampling.BICUBIC)
    lean=.07*sin(tau*frame/9)
    flame=flame.transform(flame.size,Image.Transform.AFFINE,(1,lean,0,0,1,0),Image.Resampling.BICUBIC)
    body.alpha_composite(flame,(area[0],area[1]))
    return body


def write_gif(path, frames):
    # One global palette and full-frame disposal avoid stale edge pixels.
    sample=Image.new("RGB",(SIZE[0],SIZE[1]*min(10,len(frames))))
    count=min(10,len(frames))
    for index in range(count):
        frame=frames[index*len(frames)//count]
        sample.paste(frame,(0,index*SIZE[1]),frame)
    palette=sample.quantize(colors=255,dither=Image.Dither.NONE)
    entries=palette.getpalette()[:765]+[0,0,0]
    palette.putpalette(entries)
    with path.open("wb") as file:
        for index, frame in enumerate(frames):
            patch=frame.convert("RGB").quantize(palette=palette,dither=Image.Dither.NONE)
            patch=patch.point([*range(255),0])
            patch.putpalette(entries)
            mask=frame.getchannel("A").point([255]*128+[0]*128)
            patch.paste(255,mask=mask)
            if index==0:
                header,_=GifImagePlugin.getheader(patch,info={"loop":0,"background":255,"optimize":False})
                file.writelines(header)
            file.writelines(GifImagePlugin.getdata(patch,duration=FRAME_MS,transparency=255,disposal=2))
        file.write(b";")

def main():
    OUT.mkdir(exist_ok=True)
    atlas=Image.open(PACK/"vehicle-imagegen-sheet.png").convert("RGBA")
    frames=[]
    manifest=[]
    contact=Image.new("RGB",(720,570),"#101a2b")
    draw=ImageDraw.Draw(contact)
    font=ImageFont.truetype(ROOT/"fonts/DejaVuSans-Bold.ttf",16)
    for index,(name,title,start,end,nozzle,powered) in enumerate(STATES):
        sprite=align(atlas,index,nozzle)
        sprite.save(OUT/f"{name}.png",optimize=True)
        segment=[flicker(sprite,i) if powered else sprite for i in range(end-start)]
        frames.extend(segment)
        write_gif(OUT/f"{name}.gif",segment)
        manifest.append({"state":name,"start_ms":start*FRAME_MS,"duration_ms":(end-start)*FRAME_MS,
                         "png":f"{name}.png","gif":f"{name}.gif"})
        x,y=(index%3)*240,(index//3)*285
        draw.rounded_rectangle((x+10,y+10,x+230,y+275),radius=10,fill="#162337",outline="#3a526a")
        draw.text((x+120,y+30),title,font=font,fill="#eaf3ff",anchor="mm")
        small=sprite.resize((132,227),Image.Resampling.LANCZOS)
        contact.paste(small,(x+54,y+39),small)
    write_gif(OUT/"vehicle.gif",frames)
    contact.save(OUT/"states-preview.png",optimize=True)
    layout={"size":SIZE,"nozzle_origin":NOZZLE,"states":manifest}
    (OUT/"states.json").write_text(json.dumps(layout,indent=2)+"\n")


if __name__=="__main__":
    main()
