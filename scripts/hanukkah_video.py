"""Ханукия с N зажжёнными свечами: короткое зацикленное видео 6 с (720x960).
Использование: python3 hanukkah_video.py N out.mp4
"""
import math, random, subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

N = int(sys.argv[1]); OUT = sys.argv[2]
W, H, S = 720, 960, 2
FPS, SEC = 24, 6
FR = FPS * SEC
w, h = W * S, H * S
GOLD = (217, 178, 106); GOLD_D = (168, 128, 62)
ORD = ['Первая', 'Вторая', 'Третья', 'Четвёртая', 'Пятая', 'Шестая', 'Седьмая', 'Восьмая']

# ---- статичный фон с ханукией ----
bg = Image.new('RGB', (w, h))
d = ImageDraw.Draw(bg)
for y in range(h):
    t = y / h
    d.line([(0, y), (w, y)], fill=(int(2 + 12 * t), int(28 + 30 * t), int(66 + 40 * t)))
bg = bg.convert('RGBA')

cx = w // 2
cupY = int(h * 0.42)
step = int(66 * S)
dx = [step * i for i in range(1, 5)]
xs = sorted([cx - x for x in dx] + [cx + x for x in dx])   # 8 свечей слева направо
shY = cupY - int(60 * S)                                      # шамаш выше

layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
ld = ImageDraw.Draw(layer)
lw = int(9 * S)
for x in dx:  # дуги-рукава
    ld.arc([cx - x, cupY - x, cx + x, cupY + x], start=0, end=180, fill=GOLD, width=lw)
stemTop = shY + int(20 * S)
stemBot = cupY + dx[-1] + int(40 * S)
ld.rectangle([cx - lw // 2 - S * 2, stemTop, cx + lw // 2 + S * 2, stemBot], fill=GOLD)
ld.rounded_rectangle([cx - 30 * S, stemBot - 6 * S, cx + 30 * S, stemBot + 18 * S], radius=8 * S, fill=GOLD)
ld.rounded_rectangle([cx - 110 * S, stemBot + 14 * S, cx + 110 * S, stemBot + 34 * S], radius=10 * S, fill=GOLD_D)
cupW = int(30 * S)
for x in xs:
    ld.rounded_rectangle([x - cupW // 2, cupY - 10 * S, x + cupW // 2, cupY + 6 * S], radius=4 * S, fill=GOLD)
ld.rounded_rectangle([cx - cupW // 2 - 4 * S, shY - 10 * S, cx + cupW // 2 + 4 * S, shY + 8 * S], radius=4 * S, fill=GOLD)
# свечи
cH, cW = int(78 * S), int(16 * S)
candles = [(x, cupY - 10 * S) for x in xs] + [(cx, shY - 10 * S)]
for (x, y) in candles:
    ld.rounded_rectangle([x - cW // 2, y - cH, x + cW // 2, y], radius=3 * S, fill=(244, 236, 220))
    ld.rectangle([x + cW // 6, y - cH, x + cW // 2, y], fill=(226, 214, 192))
    ld.line([x, y - cH, x, y - cH - 9 * S], fill=(60, 45, 35), width=2 * S)
bg.alpha_composite(layer)

# надписи
td = ImageDraw.Draw(bg)
fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 64 * S)
fi = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf', 34 * S)
def ctext(y, s, f, fill):
    tw = td.textlength(s, font=f); td.text(((w - tw) / 2, y), s, font=f, fill=fill)
ctext(int(h * 0.815), 'Ханука', fb, GOLD)
ctext(int(h * 0.90), ORD[N - 1] + ' свеча', fi, (201, 215, 230))

# какие свечи горят: шамаш + N крайних справа (добавляются справа налево)
lit = [len(xs)] + list(range(len(xs) - 1, len(xs) - 1 - N, -1))

# ---- спрайты ----
def glow_sprite(r):
    g = Image.new('RGBA', (r * 2, r * 2), (0, 0, 0, 0))
    gd = ImageDraw.Draw(g)
    for k in range(r, 0, -2):
        a = int(90 * (1 - k / r) ** 2)
        gd.ellipse([r - k, r - k, r + k, r + k], fill=(255, 190, 100, a))
    return g.filter(ImageFilter.GaussianBlur(r // 6))
GLOW = glow_sprite(90 * S)
BIG = glow_sprite(320 * S).resize((640 * S, 640 * S))

def flame(dr, x, y, sc, lean):
    for scale, col in ((1.0, (245, 135, 42, 200)), (0.72, (252, 196, 92, 240)), (0.4, (255, 248, 220, 255))):
        pts = []
        for i in range(0, 361, 6):
            a = math.radians(i)
            yy = -math.cos(a)
            xx = math.sin(a) * 11 * S * scale * sc
            if yy > 0:
                xx *= (1 - yy) ** 0.85 + 0.04
                ty = yy * 34 * S * scale * sc
            else:
                ty = yy * 14 * S * scale * sc
            pts.append((x + xx + lean * max(yy, 0) * 6 * S, y - 14 * S * sc - ty))
        dr.polygon(pts, fill=col)

random.seed(N)
dust = [(random.uniform(0, w), random.uniform(0, h), random.uniform(1.2, 3.2) * S, random.uniform(0.3, 1.0), random.random()) for _ in range(70)]

os.makedirs('/tmp/hfr', exist_ok=True)
for f in range(FR):
    t = f / FR
    im = bg.copy()
    warm = 0.35 + 0.65 * (len(lit) / 9)
    b = BIG.copy(); b.putalpha(b.getchannel('A').point(lambda v: int(v * warm * (0.92 + 0.08 * math.sin(2 * math.pi * 2 * t)))))
    im.alpha_composite(b, (cx - 320 * S, int(cupY - 420 * S)))
    fl = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    fd = ImageDraw.Draw(fl)
    for idx in lit:
        x, y = candles[idx]
        top = y - cH - 8 * S
        ph = idx * 1.7
        sc = 1 + 0.09 * math.sin(2 * math.pi * 3 * t + ph) + 0.05 * math.sin(2 * math.pi * 7 * t + ph * 2)
        lean = 0.35 * math.sin(2 * math.pi * 2 * t + ph)
        g = GLOW.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v * (0.8 + 0.2 * sc))))
        im.alpha_composite(g, (int(x - 90 * S), int(top - 100 * S)))
        flame(fd, x, top, sc, lean)
    for (px, py, r, sp, ph) in dust:
        yy = (py - t * sp * h * 0.25) % h
        xx = px + math.sin(2 * math.pi * (t + ph)) * 8 * S
        a = int(120 + 100 * math.sin(2 * math.pi * (2 * t + ph)))
        fd.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(240, 200, 130, max(0, a)))
    im.alpha_composite(fl.filter(ImageFilter.GaussianBlur(0.8 * S)))
    im.convert('RGB').resize((W, H), Image.LANCZOS).save(f'/tmp/hfr/{f:04d}.png')

subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', '/tmp/hfr/%04d.png',
                '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', OUT], check=True)
print('ok', OUT, os.path.getsize(OUT) // 1024, 'KB')
