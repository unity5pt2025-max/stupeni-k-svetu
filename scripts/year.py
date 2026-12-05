import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
src, out, t0, dur = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
cap=cv2.VideoCapture(src); fps=cap.get(cv2.CAP_PROP_FPS)
cap.set(cv2.CAP_PROP_POS_MSEC,t0*1000)
ok,ref=cap.read()
X0,Y0,X1,Y1=290,536,322,576   # box around "6"
tpl=cv2.cvtColor(ref[Y0-6:Y1+6,X0-30:X1+6],cv2.COLOR_BGR2GRAY)  # include part of "2" for texture
def render7(h):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',200)
    W=360;im=Image.new('RGBA',(W,W),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((88,38),'7',font=f,fill=(90,62,40,170))
    d.text((80,30),'7',font=f,fill=(226,208,176,255),stroke_width=8,stroke_fill=(62,44,30,255))
    im=im.rotate(8,resample=Image.BICUBIC)
    im=im.crop(im.getbbox())
    k=h/im.height
    return im.resize((max(1,int(im.width*k)),max(1,int(h))),Image.LANCZOS)
from PIL import ImageFilter
seven=render7(int((Y1-Y0)*0.8)).filter(ImageFilter.GaussianBlur(0.9))
n=int(dur*fps); frames=[]
cap.set(cv2.CAP_PROP_POS_MSEC,t0*1000)
for i in range(n):
    ok,fr=cap.read()
    if not ok: break
    g=cv2.cvtColor(fr,cv2.COLOR_BGR2GRAY)
    best=None
    for s in np.linspace(0.94,1.08,8):
        t=cv2.resize(tpl,None,fx=s,fy=s)
        sx,sy=X0-30-60,Y0-6-60
        win=g[sy:sy+t.shape[0]+120, sx:sx+t.shape[1]+120]
        r=cv2.matchTemplate(win,t,cv2.TM_CCOEFF_NORMED); _,mv,_,ml=cv2.minMaxLoc(r)
        if best is None or mv>best[0]: best=(mv,s,sx+ml[0],sy+ml[1])
    mv,s,tx,ty=best
    bx0=int(tx+36*s-2); by0=int(ty+6*s-3); bx1=int(tx+(36+X1-X0)*s+3); by1=int(ty+(6+Y1-Y0)*s+4)
    mask=np.zeros(g.shape,np.uint8); cv2.rectangle(mask,(bx0,by0),(bx1,by1),255,-1)
    fr=cv2.inpaint(fr,mask,6,cv2.INPAINT_TELEA)
    sv=seven.resize((int(seven.width*s),int(seven.height*s)),Image.LANCZOS)
    pil=Image.fromarray(cv2.cvtColor(fr,cv2.COLOR_BGR2RGB))
    cx=(bx0+bx1)//2; cy=(by0+by1)//2+5
    pil.alpha_composite(sv,(cx-sv.width//2, cy-sv.height//2)) if pil.mode=='RGBA' else pil.paste(sv,(cx-sv.width//2, cy-sv.height//2),sv)
    frames.append(cv2.cvtColor(np.array(pil),cv2.COLOR_RGB2BGR))
    if i%30==0: print(i,round(mv,3),round(s,3),tx,ty)
h,w=frames[0].shape[:2]
vw=cv2.VideoWriter(out,cv2.VideoWriter_fourcc(*'mp4v'),fps,(w,h))
for f in frames: vw.write(f)
vw.release(); print('frames',len(frames))
