"""Episode 21 thumbnails from real frames. Run from the repo root with the MPT venv."""
import os,sys
R=os.getcwd(); sys.path.insert(0,R+'/2_пайплайн/pipeline')
import thumb_sunburst as t
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
D=os.path.dirname(os.path.abspath(__file__)); O=R+'/3_продакшн/21_Trump_March_2026/'
W,H=t.W,t.H
def cut(f,crop): return t.make_cutout(f'{D}/{f}',crop)
def put(bg,c,scale,left,bottom,bright=1.0):
    b=c.getchannel('A').getbbox(); w=int((b[2]-b[0])*scale)
    t.place_cutout(bg,c,scale,left+w-W,bottom-H,bright)
def hook(img,lines,x,y,maxw,anchor='ls',top=250):
    font,size=t.fit_font(lines,maxw,top); st=max(8,round(size*.07)); d=ImageDraw.Draw(img); step=round(size*1.02)
    yy=y-step*(len(lines)-1)
    for l,c in zip(lines,(t.WHITE,t.YELLOW)): d.text((x,yy),l,font=font,fill=c,anchor=anchor,stroke_width=st,stroke_fill=t.BLACK); yy+=step
def badges(img):
    d=ImageDraw.Draw(img); w=t.badge(d,20,20,'MARCH',t.BRAND_RED); t.badge(d,20+w,20,'2026',t.BLACK)
    f=ImageFont.truetype(t.BADGE_FONT,34); tw=round(f.getlength('WEIRD NEWS USA'))+30; t.badge(d,W-20-tw,20,'WEIRD NEWS USA',t.BRAND_RED)
# A: two faces, question
bg=t.sunburst(640,300).convert('RGBA')
put(bg,cut('oval.png',[660,40,1200,700]),1.25,20,870,1.06)
put(bg,cut('takaichi.png',[80,0,860,720]),1.05,650,775,1.08)
im=bg.convert('RGB'); hook(im,['HE SAID THAT','TO JAPAN?!'],34,H-24,820,top=170); badges(im); im.save(O+'thumbnail.jpg',quality=94)
# B: the pen, person on the left
bg=t.sunburst(860,330).convert('RGBA')
put(bg,cut('pen.png',[120,30,975,715]),1.08,-40,760,1.05)
im=bg.convert('RGB'); hook(im,['5 MINUTES','ON A PEN'],W-36,570,560,anchor='rs',top=190); badges(im); im.save(O+'thumbnail_B.jpg',quality=94)
# C: podium in Miami
bg=t.sunburst(930,300).convert('RGBA')
put(bg,cut('miami.png',[330,60,920,720]),1.35,570,960,1.35)
im=bg.convert('RGB'); hook(im,['"STRAIT OF','TRUMP"'],34,H-24,640); badges(im); im.save(O+'thumbnail_C.jpg',quality=94)
