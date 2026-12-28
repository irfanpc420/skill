"""Original, deterministic motion backgrounds, rendered one RGB frame at a time."""
import math
import os
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def font(size):
    choices = [os.getenv("STUDIO_FONT"), "DejaVuSans-Bold.ttf", "Arial Bold.ttf", "arialbd.ttf",
               "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
    for name in choices:
        if name:
            try:
                return ImageFont.truetype(name, max(9, round(size)))
            except OSError:
                continue
    raise ValueError("Set STUDIO_FONT to a local TrueType font")


def gradient(height, stops):
    y = np.linspace(0, 1, height)
    return np.stack([np.interp(y, [x[0] for x in stops], [x[1][i] for x in stops])
                     for i in range(3)], axis=1).astype(np.uint8)


def title_card(w, h, shot):
    layer = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(layer)
    unit = min(w, h)
    for key, y, size, spacing in (("title", .49, .133, .045), ("kicker", .365, .023, .009)):
        y += .11 if shot["scene"] == "orbit" else .14
        value = shot.get(key, "")
        if not value:
            continue
        f = font(size*unit)
        gap = spacing*unit if value.isascii() else 0
        parts = list(value) if gap else [value]
        width = sum(f.getlength(c) for c in parts) + gap*(len(parts)-1)
        scale = min(1, .85*w/width)
        f = font(size*unit*scale)
        gap *= scale
        width = sum(f.getlength(c) for c in parts) + gap*(len(parts)-1)
        if width > .91*w:
            raise ValueError("Shorten the title or use a larger canvas")
        x = (w-width)/2
        for c in parts:
            d.text((x, y*h), c, font=f, fill="#fff4df", anchor="lm")
            x += f.getlength(c) + gap
    return layer


def frames(shot, w, h):
    scene = shot["scene"]
    rng = random.Random(234)
    unit = min(w, h)
    stars = [(rng.random(), rng.random()*.63, rng.random()) for _ in range(round(w*h/3900))]
    sky = {
        "orbit": [(0,(4,10,28)), (.6,(28,52,87)), (1,(214,109,80))],
        "summit": [(0,(18,18,54)), (.33,(114,68,115)), (.61,(255,148,95)), (1,(255,198,131))],
        "lagoon": [(0,(6,31,60)), (.37,(72,132,155)), (.65,(255,174,111)), (1,(242,122,79))],
    }[scene]
    base = gradient(h, sky)
    title = title_card(w, h, shot)
    alpha = title.getchannel("A")
    x = np.arange(w, dtype=np.float32)
    horizon = int(h*.68)
    reflections = np.arange(h-horizon, dtype=np.float32)
    water = np.random.default_rng(32).uniform(-1, 1, len(reflections))
    for frame in range(shot["frames"]):
        t = frame / (shot["frames"]-1)
        phase = t*math.pi
        canvas = Image.fromarray(np.broadcast_to(base[:, None, :], (h, w, 3)).copy())
        d = ImageDraw.Draw(canvas, "RGBA")
        for sx, sy, z in stars:
            px, py = (sx*w-t*z*unit*.045) % w, sy*h
            r = .00095*unit*z
            d.ellipse((px-r, py-r, px+r, py+r), fill=(246,245,221,round(125+85*math.sin(phase*2+z*70))))
        if scene == "orbit":
            cx, cy = w*.5, h*(1.31-.1*t)
            radius = h*.99
            for i in range(32, 0, -1):
                r = radius+i*unit*.003
                d.ellipse((cx-r,cy-r,cx+r,cy+r), fill=(93,203,248,8))
            for i, color in enumerate(("#e6f9ff", "#71b5c5", "#38678a", "#112947", "#08182e", "#061327")):
                y = cy+i**2*unit*.003
                d.ellipse((cx-radius,y-radius,cx+radius,y+radius), fill=color)
            px, py = w*(.28+.22*t), h*(.175-.043*t)
            r = unit*.051
            d.ellipse((px-r,py-r,px+r,py+r), fill="#ffcf9c")
            d.ellipse((px-r*.76,py-r*.94,px+r,py+r), fill="#10223c")
            for i in range(3):
                off = unit*(.43+i*.019)
                d.arc((cx-w,cy-radius+off,cx+w,cy+radius+off), 210, 330, fill=(119,199,202,55))
        else:
            cx = w*(.66-.07*t) if scene == "lagoon" else w*.5
            cy = h*(.36+.045*t if scene == "lagoon" else .36-.09*t)
            radius = unit*(.112 if scene == "lagoon" else .16)
            for i in range(26, 0, -1):
                r = radius*(1+i*.07)
                d.ellipse((cx-r,cy-r,cx+r,cy+r), fill=(255,174,114,6))
            d.ellipse((cx-radius,cy-radius,cx+radius,cy+radius), fill="#ffe7ad")
            for i, color in enumerate(["#9c6375","#774e6a","#503e61","#312f50","#16253d","#081a2d"]):
                u = x/w + .013*(i+1)*t
                y = np.zeros(w)
                for octave in range(9):
                    k = 2**octave
                    y += np.sin((u*9.7+i*3+octave)*k) / k**.93
                level = .41+i*.052 if scene == "lagoon" else .43+i*.093
                heights = h*(level + .043*y - (.18 if scene == "summit" else .14)*abs(2*x/w-1)**2)
                d.polygon([(0,h), *enumerate(heights.astype(int).tolist()), (w,h)], fill=color)
            if scene == "lagoon":
                depth = reflections / (h-horizon)
                src = np.asarray(canvas)
                ix = (horizon-1-reflections*.9+water*(1+depth*5)
                      +np.sin(depth*95-phase*3)*(1+depth*6)).astype(int)
                lake = src[ix].astype(np.float32)
                lake *= (.88-depth*.68)[:,None,None]
                canvas.paste(Image.fromarray(lake.astype(np.uint8)), (0,horizon))
                d = ImageDraw.Draw(canvas, "RGBA")
                for j, v in enumerate(water):
                    xx = cx + v*unit*.115
                    length = unit*.06*(.5+.5*math.sin(j*37+phase*4))
                    d.line((xx-length,horizon+j,xx+length,horizon+j),
                           fill=(255,183,114,int((1-abs(v))**2*110)))
            for i in range(5):
                bx = w*(.12+.26*t)+unit*i*.036
                by = h*.233+unit*.018*math.sin(i*2.1)-t*h*.04
                wing = unit*.008
                beat = math.sin(phase*9+i)*wing*.6
                d.line([(bx-wing,by-beat), (bx,by), (bx+wing,by-beat)],
                       fill="#132239", width=max(1, round(unit/480)))
        fade = max(0, min(1, (t-.05)*5, (1-t)*6))
        if fade:
            mask = alpha.point(lambda a: round(a*fade))
            canvas.paste(title, (0, round((1-fade)*unit*.035)), mask)
        yield canvas.tobytes()
