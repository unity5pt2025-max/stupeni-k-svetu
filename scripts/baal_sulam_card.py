"""Открытка-цитата в стиле «Бааль Сулам»: портрет сверху, имя слева, источник справа, цитата внизу.

python3 scripts/baal_sulam_card.py "<цитата>" "<источник>" <out.png> [--photo portrait.png] [--name "Бааль Сулам"] [--max 64]
"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import argparse, re, os

ap = argparse.ArgumentParser()
ap.add_argument('quote'); ap.add_argument('source'); ap.add_argument('out')
ap.add_argument('--photo', default=os.path.join(os.path.dirname(__file__), '..', 'static', 'baal-sulam.png'))
ap.add_argument('--name', default='Бааль Сулам')
ap.add_argument('--max', type=int, default=64)
a = ap.parse_args()

S = 2
W, H = 1080 * S, 1440 * S
RB = '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
RI = '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto-Italic[wdth,wght].ttf'
INK = (22, 22, 26)

def font(path, size, wght, wdth=100):
    f = ImageFont.truetype(path, int(size * S))
    try:
        f.set_variation_by_axes([wght, wdth])
    except Exception:
        pass
    return f

# небесный фон: светлее в середине, голубее к краям
img = Image.new('RGB', (W, H))
top, mid, bot = (176, 204, 238), (236, 243, 251), (198, 220, 244)
px = img.load()
grad = Image.new('RGB', (1, H))
for y in range(H):
    t = y / H
    c0, c1, k = (top, mid, t / 0.55) if t < 0.55 else (mid, bot, (t - 0.55) / 0.45)
    grad.putpixel((0, y), tuple(int(c0[i] + (c1[i] - c0[i]) * k) for i in range(3)))
img = grad.resize((W, H))
glow = Image.new('L', (W // 8, H // 8), 0)
ImageDraw.Draw(glow).ellipse((W // 8 * 0.1, H // 8 * 0.35, W // 8 * 0.9, H // 8 * 0.95), fill=90)
glow = glow.filter(ImageFilter.GaussianBlur(30)).resize((W, H))
img = Image.composite(Image.new('RGB', (W, H), (246, 250, 255)), img, glow)
d = ImageDraw.Draw(img)

# портрет
ph = Image.open(a.photo).convert('RGB')
pw_, ph_ = 400 * S, int(400 * S * ph.height / ph.width)
ph = ph.resize((pw_, ph_), Image.LANCZOS)
px0, py0 = (W - pw_) // 2, 56 * S
sh = Image.new('L', (W, H), 0)
ImageDraw.Draw(sh).rectangle((px0 + 8 * S, py0 + 10 * S, px0 + pw_ + 8 * S, py0 + ph_ + 10 * S), fill=80)
sh = sh.filter(ImageFilter.GaussianBlur(10 * S))
img = Image.composite(Image.new('RGB', (W, H), (90, 110, 140)), img, sh)
img.paste(ph, (px0, py0))
d = ImageDraw.Draw(img)

def wrap(text, f, maxw):
    text = re.sub(r'(^|\s)([А-Яа-яЁё]{1,2}) ', lambda m: m.group(1) + m.group(2) + '\u00a0', text)
    text = re.sub(r' (—|–)', '\u00a0\\1', text)
    lines, cur = [], ''
    for w in text.split(' '):
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines

side = px0 - 40 * S
# имя слева
nf = font(RI, 44, 800)
ny = py0 + 150 * S
for ln in a.name.split(' '):
    d.text((44 * S, ny), ln, font=nf, fill=INK); ny += int(52 * S)
# источник справа (сжатый шрифт, по центру колонки)
sf = font(RB, 34, 500, 75)
src_lines = wrap('«' + a.source + '»', sf, side)
sy = py0 + 150 * S
cx = px0 + pw_ + (W - px0 - pw_) // 2
for ln in src_lines:
    lw = d.textlength(ln, font=sf)
    d.text((cx - lw / 2, sy), ln, font=sf, fill=INK); sy += int(46 * S)

# цитата
qtop, qbot = py0 + ph_ + 44 * S, H - 50 * S
maxw = W - 2 * 70 * S
for size in range(a.max, 30, -2):
    qf = font(RI, size, 800)
    lines = wrap(a.quote, qf, maxw)
    lh = int(size * S * 1.22)
    if lh * len(lines) <= qbot - qtop:
        break
y = qtop + (qbot - qtop - lh * len(lines)) // 2
for ln in lines:
    lw = d.textlength(ln, font=qf)
    d.text(((W - lw) / 2, y), ln, font=qf, fill=INK)
    y += lh

img.resize((W // S, H // S), Image.LANCZOS).save(a.out)
print('ok', size, len(lines))
