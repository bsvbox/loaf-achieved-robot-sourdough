"""Render the Loaf Achieved entry picture locally with Pillow.

Drawn at 2x and downscaled for smooth edges. The submitted entry.png is
the file this script produces; main.py only copies it to /output.
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor
W = H = 1024 * S
random.seed(1407)


def C(hexcode, a=255):
    h = hexcode.lstrip('#')
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def layer():
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def paste(base, lay, blur=0):
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
    base.alpha_composite(lay)


def vgrad(top, bottom):
    small = Image.new('RGBA', (1, 256))
    for y in range(256):
        t = y / 255
        small.putpixel((0, y), tuple(
            int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    return small.resize((W, H))


def rr(d, box, rad, **kw):
    d.rounded_rectangle([v * S for v in box], radius=rad * S, **kw)


def el(d, box, **kw):
    d.ellipse([v * S for v in box], **kw)


def poly(d, pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)


def line(d, pts, fill, width):
    d.line([(x * S, y * S) for x, y in pts], fill=fill,
           width=int(width * S), joint='curve')
    for x, y in (pts[0], pts[-1]):
        r = width / 2
        el(d, [x - r, y - r, x + r, y + r], fill=fill)


def arc(d, box, start, end, fill, width):
    d.arc([v * S for v in box], start, end, fill=fill, width=int(width * S))


def blob(d, cx, cy, rx, ry, fill, wobble=0.25, seed=1):
    rng = random.Random(seed)
    pts = []
    for i in range(28):
        a = 2 * math.pi * i / 28
        r = 1 + wobble * math.sin(3 * a + seed) * 0.6 + rng.uniform(-0.08, 0.08)
        pts.append((cx + rx * r * math.cos(a), cy + ry * r * math.sin(a)))
    poly(d, pts, fill=fill)


def speckle(d, cx, cy, rx, ry, n, color, rmax=5, seed=2):
    rng = random.Random(seed)
    for _ in range(n):
        a = rng.uniform(0, 2 * math.pi)
        t = math.sqrt(rng.uniform(0, 1))
        x, y = cx + rx * t * math.cos(a), cy + ry * t * math.sin(a)
        r = rng.uniform(1.2, rmax) * (1.1 - t * 0.6)
        el(d, [x - r, y - r * 0.7, x + r, y + r * 0.7],
           fill=color[:3] + (rng.randint(120, 235),))


img = vgrad(C('#f7e3c2'), C('#eebd8f'))

# --- warm kitchen backdrop -------------------------------------------------
bg = layer(); d = ImageDraw.Draw(bg)
# arched window, morning light, left
rr(d, [70, 90, 330, 470], 120, fill=C('#fff3d6'))
rr(d, [92, 112, 308, 448], 100, fill=C('#ffe9b8'))
el(d, [120, 140, 230, 250], fill=C('#ffd873'))
for x in (196,):
    line(d, [(x, 112), (x, 448)], C('#e8b877'), 10)
line(d, [(92, 290), (308, 290)], C('#e8b877'), 10)
rr(d, [70, 90, 330, 470], 120, outline=C('#c98d54'), width=12 * S)
# sun rays
for pts in ([(330, 180), (700, 330), (330, 330)],
            [(330, 360), (760, 560), (330, 470)]):
    poly(d, pts, fill=C('#ffdf9e', 70))
# shelf with jars, right
rr(d, [700, 292, 975, 314], 8, fill=C('#b9793f'))
for i, (x, col, hgt) in enumerate([(725, '#d96f4e', 80), (800, '#7fae8b', 60),
                                   (868, '#e3a857', 88)]):
    rr(d, [x, 292 - hgt, x + 56, 292], 14, fill=C(col))
    rr(d, [x + 6, 284 - hgt, x + 50, 298 - hgt], 6, fill=C('#8a5a33'))
    el(d, [x + 10, 292 - hgt + 16, x + 26, 292 - hgt + 44], fill=C('#ffffff', 70))
# hanging lamp
line(d, [(838, 0), (838, 92)], C('#8a5a33'), 6)
poly(d, [(778, 150), (898, 150), (862, 88), (814, 88)], fill=C('#c9553e'))
el(d, [812, 140, 864, 176], fill=C('#ffe6a3'))
paste(img, bg)
glow = layer(); d = ImageDraw.Draw(glow)
el(d, [700, 60, 976, 330], fill=C('#ffca7a', 90))
paste(img, glow, blur=60)

# counter
ct = layer(); d = ImageDraw.Draw(ct)
poly(d, [(0, 800), (1024, 770), (1024, 1024), (0, 1024)], fill=C('#a96f3c'))
poly(d, [(0, 800), (1024, 770), (1024, 812), (0, 845)], fill=C('#c98d54'))
for i in range(5):
    y = 870 + i * 36
    line(d, [(0, y), (1024, y - 26)], C('#8a5a33', 110), 4)
paste(img, ct)

# soft shadow under robot
sh = layer(); d = ImageDraw.Draw(sh)
el(d, [300, 880, 730, 960], fill=C('#7a4a24', 130))
paste(img, sh, blur=26)

# --- tipped flour sack, left ----------------------------------------------
sk = layer(); d = ImageDraw.Draw(sk)
blob(d, 205, 905, 150, 42, C('#fffaf0', 235), seed=7)          # spill puddle
blob(d, 212, 822, 96, 104, C('#e8dcc4'), wobble=0.10, seed=5)
poly(d, [(140, 762), (168, 716), (262, 706), (292, 758), (240, 782),
         (172, 786)], fill=C('#f4ead2'))
blob(d, 216, 724, 62, 24, C('#ffffff', 240), seed=6)
rr(d, [168, 772, 262, 838], 12, fill=C('#c9553e'))
el(d, [196, 786, 234, 824], fill=C('#f7e3c2'))                  # wheat badge dot
for a in (-0.6, 0, 0.6):
    line(d, [(215, 822), (215 + 16 * math.sin(a), 822 - 26 * math.cos(a))],
         C('#c9553e'), 5)
blob(d, 300, 880, 60, 26, C('#ffffff', 240), seed=9)
speckle(d, 230, 905, 170, 40, 90, C('#ffffff'), seed=11)
paste(img, sk)

# --- robot arms (behind board, raised) -------------------------------------
arm = layer(); d = ImageDraw.Draw(arm)
line(d, [(392, 640), (318, 470), (330, 292)], C('#5f8f8a'), 46)   # left arm up
line(d, [(632, 640), (712, 480), (664, 338)], C('#5f8f8a'), 46)   # right arm up
line(d, [(392, 640), (318, 470), (330, 292)], C('#7fb3ac'), 30)
line(d, [(632, 640), (712, 480), (664, 338)], C('#7fb3ac'), 30)
for x, y in [(318, 470), (712, 480)]:                              # elbow joints
    el(d, [x - 30, y - 30, x + 30, y + 30], fill=C('#4c7671'))
    el(d, [x - 12, y - 12, x + 12, y + 12], fill=C('#9fd0c8'))
paste(img, arm)

# --- body + apron -----------------------------------------------------------
bd = layer(); d = ImageDraw.Draw(bd)
rr(d, [392, 600, 632, 872], 90, fill=C('#7fb3ac'))                 # torso shell
rr(d, [392, 600, 470, 872], 90, fill=C('#93c4bd'))                 # side light
# apron
poly(d, [(448, 612), (576, 612), (612, 856), (412, 856)], fill=C('#fdf6e9'))
poly(d, [(448, 612), (500, 612), (478, 856), (412, 856)], fill=C('#f3e7cf'))
line(d, [(448, 612), (512, 560)], C('#fdf6e9'), 16)                # neck straps
line(d, [(576, 612), (512, 560)], C('#fdf6e9'), 16)
rr(d, [462, 742, 562, 824], 16, outline=C('#d9c39a'), width=6 * S)  # pocket
# stitched heart on pocket
heart = []
for i in range(40):
    t = 2 * math.pi * i / 40
    hx = 16 * math.sin(t) ** 3
    hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
    heart.append((512 + hx * 1.5, 778 - hy * 1.5))
poly(d, heart, fill=C('#e0705a'))
# flour battle damage on apron
blob(d, 470, 680, 40, 26, C('#ffffff', 205), seed=21)
blob(d, 575, 720, 30, 42, C('#ffffff', 185), seed=23)
blob(d, 512, 845, 78, 18, C('#ffffff', 200), seed=25)
speckle(d, 512, 730, 105, 130, 130, C('#ffffff'), seed=27)
# feet
rr(d, [408, 858, 492, 902], 20, fill=C('#4c7671'))
rr(d, [532, 858, 616, 902], 20, fill=C('#4c7671'))
paste(img, bd)

# --- head -------------------------------------------------------------------
hd = layer(); d = ImageDraw.Draw(hd)
# antenna with a flour-dusted bobble
line(d, [(512, 392), (512, 330)], C('#4c7671'), 12)
el(d, [486, 296, 538, 348], fill=C('#e8a13c'))
el(d, [496, 304, 520, 328], fill=C('#ffd873'))
blob(d, 528, 306, 22, 14, C('#ffffff', 230), seed=31)
# ear caps
el(d, [330, 492, 392, 574], fill=C('#e8a13c'))
el(d, [632, 492, 694, 574], fill=C('#e8a13c'))
el(d, [348, 510, 376, 556], fill=C('#c47f27'))
el(d, [648, 510, 676, 556], fill=C('#c47f27'))
# shell
rr(d, [356, 378, 668, 640], 110, fill=C('#a8d3cb'))
rr(d, [356, 378, 470, 640], 110, fill=C('#bfe0d9'))
# face screen
rr(d, [392, 414, 632, 604], 84, fill=C('#23424a'))
rr(d, [392, 414, 632, 500], 84, fill=C('#2c525c'))
# hopeful round eye (left) + proud squint (right)
el(d, [438, 472, 492, 532], fill=C('#ffd873'))
el(d, [452, 486, 478, 518], fill=C('#fff3c4'))
el(d, [446, 478, 462, 494], fill=C('#ffffff'))
arc(d, [534, 478, 600, 534], 200, 340, C('#ffd873'), 17)          # squint crescent
arc(d, [534, 478, 600, 534], 215, 325, C('#fff3c4'), 8)
# raised hopeful brows
arc(d, [430, 438, 500, 486], 200, 330, C('#9fd0c8'), 10)
arc(d, [532, 442, 604, 488], 205, 335, C('#9fd0c8'), 10)
# small proud open smile
d.pieslice([482 * S, 520 * S, 546 * S, 578 * S], 15, 165, fill=C('#ffd873'))
d.pieslice([494 * S, 532 * S, 534 * S, 570 * S], 15, 165, fill=C('#b3543f'))
# rosy cheeks
el(d, [414, 528, 466, 562], fill=C('#f2a18a', 190))
el(d, [562, 528, 614, 562], fill=C('#f2a18a', 190))
# flour dusting: cap of white on top, smears on screen and shell
blob(d, 470, 392, 120, 40, C('#ffffff', 245), seed=37)
blob(d, 590, 404, 74, 30, C('#ffffff', 235), seed=39)
blob(d, 408, 452, 34, 56, C('#ffffff', 215), seed=41)
blob(d, 622, 560, 30, 48, C('#ffffff', 200), seed=43)
speckle(d, 512, 430, 150, 60, 110, C('#ffffff'), seed=45)
speckle(d, 512, 520, 120, 90, 46, C('#ffffff'), rmax=3.4, seed=47)
paste(img, hd)
# eye glow
gl = layer(); d = ImageDraw.Draw(gl)
el(d, [420, 454, 510, 550], fill=C('#ffca7a', 80))
el(d, [524, 462, 612, 544], fill=C('#ffca7a', 70))
paste(img, gl, blur=22)

# --- board + lopsided loaf, hoisted and tilting -----------------------------
loaf = layer(); d = ImageDraw.Draw(loaf)
# board, tilted so the right end dips, held clear above the head
poly(d, [(232, 272), (800, 352), (790, 390), (222, 310)], fill=C('#b9793f'))
poly(d, [(232, 272), (800, 352), (796, 368), (228, 288)], fill=C('#d29a5b'))
for i in range(3):
    line(d, [(264 + i * 8, 288 + i * 2), (756, 360 + i * 8)], C('#9c6530', 140), 4)
# loaf body: round proud dome on the left, sagging to a droopy right snout
# that flops past the board's dipping end
body = [(298, 276), (300, 224), (332, 176), (392, 140), (468, 126),
        (544, 138), (606, 168), (654, 214), (700, 268), (754, 316),
        (788, 370), (774, 416), (726, 404), (668, 372), (560, 340),
        (452, 314), (362, 292), (310, 286)]
poly(d, body, fill=C('#c97e3d'))
# crust shading: darker base, golden top light
poly(d, [(298, 276), (362, 292), (452, 314), (560, 340), (668, 372),
         (726, 404), (774, 416), (788, 370), (754, 316), (690, 292),
         (540, 288), (410, 268), (320, 252)],
     fill=C('#a85f27'))
blob(d, 450, 172, 124, 46, C('#e8a857', 235), wobble=0.12, seed=51)
blob(d, 556, 200, 80, 36, C('#df9a48', 220), wobble=0.12, seed=53)
# droopy snout highlight
blob(d, 748, 352, 40, 34, C('#e8a857', 230), wobble=0.15, seed=55)
# scoring slashes: curved, pale, with a toasted lip
for cx, cy, ln, ang in [(396, 188, 88, -0.48), (498, 172, 100, -0.4),
                        (592, 204, 80, -0.28)]:
    pts = []
    for i in range(17):
        t = i / 16 - 0.5
        bow = 14 * (1 - (2 * t) ** 2)
        pts.append((cx + ln * t * math.cos(ang) - bow * math.sin(ang),
                    cy + ln * t * math.sin(ang) + bow * math.cos(ang)))
    line(d, pts, C('#a85f27'), 17)
    line(d, [(x, y - 4) for x, y in pts], C('#f7e3c2'), 12)
    line(d, [(x, y - 6) for x, y in pts], C('#fffaf0'), 6)
# flour dusting on crust
speckle(d, 480, 196, 185, 72, 150, C('#ffffff'), rmax=4.2, seed=57)
blob(d, 350, 226, 38, 24, C('#ffffff', 170), seed=59)
# steam curls
for cx, ph in [(420, 0), (540, 2.1), (650, 4.0)]:
    pts = [(cx + 20 * math.sin(ph + t * 2.6), 112 - t * 66)
           for t in [i / 24 for i in range(25)]]
    line(d, pts, C('#ffffff', 165), 11)
paste(img, loaf)

# hands gripping board ends
hn = layer(); d = ImageDraw.Draw(hn)
for x, y in [(330, 300), (664, 356)]:
    el(d, [x - 34, y - 30, x + 34, y + 34], fill=C('#7fb3ac'))
    for i in range(3):
        fx = x - 20 + i * 20
        rr(d, [fx - 9, y - 40, fx + 9, y - 6], 9, fill=C('#93c4bd'))
    blob(d, x, y - 8, 26, 16, C('#ffffff', 215), seed=int(x))
paste(img, hn)

# falling crumbs + flour puffs: the punchline in motion
cr = layer(); d = ImageDraw.Draw(cr)
rng = random.Random(99)
for _ in range(26):
    x = rng.uniform(640, 820); y = rng.uniform(420, 640)
    r = rng.uniform(3, 9)
    el(d, [x - r, y - r, x + r, y + r], fill=C('#c97e3d', rng.randint(150, 255)))
blob(d, 268, 430, 52, 34, C('#ffffff', 150), seed=61)
blob(d, 720, 620, 60, 36, C('#ffffff', 120), seed=65)
speckle(d, 512, 380, 330, 260, 120, C('#ffffff'), rmax=3.6, seed=67)
paste(img, cr)

# pride sparkles
sp = layer(); d = ImageDraw.Draw(sp)
for cx, cy, r in [(150, 540, 20), (806, 470, 20), (176, 640, 15), (862, 640, 15)]:
    poly(d, [(cx, cy - r), (cx + r * 0.28, cy - r * 0.28), (cx + r, cy),
             (cx + r * 0.28, cy + r * 0.28), (cx, cy + r),
             (cx - r * 0.28, cy + r * 0.28), (cx - r, cy),
             (cx - r * 0.28, cy - r * 0.28)], fill=C('#ffd873', 235))
paste(img, sp)

# warm vignette
vg = layer(); d = ImageDraw.Draw(vg)
el(d, [-260, -260, 1284, 1284], outline=C('#8a4a1e', 120), width=300 * S)
paste(img, vg, blur=120)

out = img.convert('RGB').resize((1024, 1024), Image.LANCZOS)
out.save('entry.png', optimize=True)
print('entry.png written')
