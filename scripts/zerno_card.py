from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys, random

S = 2  # draw at 2x, then downscale for smooth edges
W = H = 1080 * S
LORA = '/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
LORA_I = '/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'

def font(path, size, style):
    f = ImageFont.truetype(path, size * S)
    try:
        f.set_variation_by_name(style)
    except Exception:
        pass
    return f

BG = (246, 239, 226)
INK = (52, 34, 24)
GOLD = (156, 112, 46)
SOFT = (120, 98, 80)

quote = sys.argv[1]
author = 'Михаэль Лайтман'
src = sys.argv[2]
out = sys.argv[3]

img = Image.new('RGB', (W, H), BG)
d = ImageDraw.Draw(img)

# soft warm glow behind the text
glow = Image.new('L', (W // 4, H // 4), 0)
gd = ImageDraw.Draw(glow)
gd.ellipse((W // 4 * 0.12, H // 4 * 0.18, W // 4 * 0.88, H // 4 * 0.82), fill=60)
glow = glow.filter(ImageFilter.GaussianBlur(40)).resize((W, H))
img = Image.composite(Image.new('RGB', (W, H), (252, 247, 236)), img, glow)
d = ImageDraw.Draw(img)

# thin double frame
m = 46 * S
d.rectangle((m, m, W - m, H - m), outline=GOLD + (), width=2 * S)
d.rectangle((m + 12 * S, m + 12 * S, W - m - 12 * S, H - m - 12 * S), outline=(214, 192, 150), width=1 * S)

# grain icon: a sprouting seed
cx, cy = W // 2, 150 * S
d.ellipse((cx - 13 * S, cy - 4 * S, cx + 13 * S, cy + 30 * S), fill=GOLD)
d.line((cx, cy, cx, cy - 26 * S), fill=GOLD, width=3 * S)
d.ellipse((cx - 22 * S, cy - 36 * S, cx - 1 * S, cy - 22 * S), fill=GOLD)
d.ellipse((cx + 1 * S, cy - 44 * S, cx + 24 * S, cy - 28 * S), fill=GOLD)

# label
lab = font(LORA, 30, 'SemiBold')
t = 'З Е Р Н О   Д Н Я'
tw = d.textlength(t, font=lab)
d.text(((W - tw) / 2, cy + 52 * S), t, font=lab, fill=GOLD)

# quote: fit size
def wrap(text, f, maxw):
    import re
    text = re.sub(r'(^|\s)([А-Яа-яЁё]{1,2}) ', lambda m: m.group(1)+m.group(2)+'\u00a0', text)
    words, lines, cur = text.split(' '), [], ''
    for w in words:
        test = (cur + ' ' + w).strip()
        if d.textlength(test, font=f) <= maxw:
            cur = test
        else:
            lines.append(cur); cur = w
    lines.append(cur)
    return lines

maxw = W - 2 * 150 * S
top, bottom = 300 * S, 800 * S
for size in range(int(sys.argv[4]) if len(sys.argv)>4 else 60, 30, -2):
    qf = font(LORA_I, size, 'Italic')
    lines = wrap('«' + quote + '»', qf, maxw)
    lh = int(size * S * 1.42)
    if lh * len(lines) <= bottom - top:
        break
y = top + (bottom - top - lh * len(lines)) // 2
for ln in lines:
    lw = d.textlength(ln, font=qf)
    d.text(((W - lw) / 2, y), ln, font=qf, fill=INK)
    y += lh

# rule + author + source
ry = 840 * S
d.line((W // 2 - 60 * S, ry, W // 2 + 60 * S, ry), fill=GOLD, width=2 * S)
af = font(LORA, 34, 'SemiBold')
aw = d.textlength(author, font=af)
d.text(((W - aw) / 2, ry + 22 * S), author, font=af, fill=INK)
sf = font(LORA, 24, 'Regular')
sw = d.textlength(src, font=sf)
d.text(((W - sw) / 2, ry + 72 * S), src, font=sf, fill=SOFT)

# channel name, small at the bottom
cf = font(LORA, 20, 'Regular')
c = 'Между нами о науке Каббала'
cw = d.textlength(c, font=cf)
d.text(((W - cw) / 2, H - m - 52 * S), c, font=cf, fill=(170, 146, 112))

img.resize((1080, 1080), Image.LANCZOS).save(out)
print('ok', size)
