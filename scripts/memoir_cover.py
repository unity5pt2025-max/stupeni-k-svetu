from PIL import Image, ImageDraw, ImageFont, ImageFilter
import math, random
W,H=600,840
S=2
img=Image.new('RGB',(W*S,H*S))
d=ImageDraw.Draw(img)
# vertical gradient navy
for y in range(H*S):
    t=y/(H*S)
    r=int(2+(11-2)*t); g=int(35+(52-35)*t); b=int(76+(102-76)*t)
    d.line([(0,y),(W*S,y)],fill=(r,g,b))
# soft glow behind candle
glow=Image.new('RGBA',(W*S,H*S),(0,0,0,0))
gd=ImageDraw.Draw(glow)
cx,cy=W*S//2,int(H*S*0.40)
for rad in range(260*S,0,-6):
    a=int(70*(1-rad/(260*S))**2)
    gd.ellipse([cx-rad,cy-rad,cx+rad,cy+rad],fill=(245,180,100,a))
glow=glow.filter(ImageFilter.GaussianBlur(30))
img=Image.alpha_composite(img.convert('RGBA'),glow)
d=ImageDraw.Draw(img)
gold=(222,184,120)
# double frame
m=28*S
d.rectangle([m,m,W*S-m,H*S-m],outline=gold,width=2*S)
d.rectangle([m+10*S,m+10*S,W*S-m-10*S,H*S-m-10*S],outline=(222,184,120,140),width=1*S)
# candle
cw,ch=38*S,150*S
top=cy+10*S
d.rounded_rectangle([cx-cw//2,top,cx+cw//2,top+ch],radius=6*S,fill=(240,228,205))
d.rectangle([cx-cw//2,top+ch-8*S,cx+cw//2,top+ch],fill=(214,198,170))
# holder
d.rounded_rectangle([cx-70*S,top+ch,cx+70*S,top+ch+14*S],radius=7*S,fill=gold)
# wick
d.line([cx,top-2*S,cx,top-18*S],fill=(60,40,30),width=3*S)
# flame
fl=Image.new('RGBA',(W*S,H*S),(0,0,0,0)); fd=ImageDraw.Draw(fl)
def flame(scale,color):
    pts=[]
    for i in range(0,361,4):
        a=math.radians(i)
        x=math.sin(a)*22*S*scale
        yy=-math.cos(a)
        y=(yy*48 if yy>0 else yy*30)*S*scale
        # teardrop: narrow top
        if yy>0: x*= (1-yy)**0.9+0.05
        pts.append((cx+x, top-52*S - y*-1 if False else top-50*S+(-y)))
    fd.polygon(pts,fill=color)
flame(1.25,(245,135,42,170)); flame(1.0,(250,190,90,230)); flame(0.6,(255,245,210,255))
fl=fl.filter(ImageFilter.GaussianBlur(2*S))
img=Image.alpha_composite(img,fl)
d=ImageDraw.Draw(img)
def ctext(y,txt,font,fill):
    w=d.textlength(txt,font=font); d.text(((W*S-w)/2,y),txt,font=font,fill=fill)
fb='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
fr='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
fi='/usr/share/fonts/truetype/dejavu/DejaVuSerifCondensed-Italic.ttf'
ctext(78*S,'ФЕЙГА АШЛАГ',ImageFont.truetype(fr,22*S),gold)
d.line([W*S//2-60*S,118*S,W*S//2+60*S,118*S],fill=gold,width=1*S)
ctext(560*S,'Воспоминания',ImageFont.truetype(fb,52*S),(255,255,255))
ctext(632*S,'вдовы рава',ImageFont.truetype(fi,30*S),(201,215,230))
ctext(672*S,'Баруха Ашлага',ImageFont.truetype(fi,30*S),(201,215,230))
ctext(748*S,'вечер воспоминаний о РАБАШе',ImageFont.truetype(fr,17*S),gold)
img=img.convert('RGB').resize((W,H),Image.LANCZOS)
img.save('/home/claude/cards/memoirs.jpg',quality=90)
