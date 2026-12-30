"""Three thumbnails for episode 20. Real frames only. The crown stays in its display case, never on a head."""
import os,sys
sys.path.insert(0,'2_пайплайн/pipeline')
import thumb_sunburst as t
from PIL import Image,ImageDraw,ImageEnhance,ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); OUT='3_продакшн/20_Trump_October_2025/'
def finish(img,hook,l,r,name,max_w=700):
    img=img.convert('RGB'); t.draw_hook(img,hook,max_w); d=ImageDraw.Draw(img)
    w=t.badge(d,20,20,l,t.BRAND_RED); t.badge(d,20+w,20,r,t.BLACK)
    f=t.ImageFont.truetype(t.BADGE_FONT,34); tw=round(f.getlength('WEIRD NEWS USA'))+30
    t.badge(d,t.W-20-tw,20,'WEIRD NEWS USA',t.BRAND_RED); img.save(OUT+name,quality=94)
def full(path,box,bright):
    im=Image.open(D+'/'+path).convert('RGB').crop(box).resize((t.W,t.H),Image.LANCZOS)
    im=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(bright)).enhance(1.08)).enhance(1.15).filter(ImageFilter.UnsharpMask(1.5,70,3)).convert('RGBA')
    g=Image.new('L',(1,t.H)); [g.putpixel((0,y),max(0,int((y-380)/340*150))) for y in range(t.H)]
    sh=Image.new('RGBA',im.size,(0,0,0,255)); sh.putalpha(g.resize(im.size)); im.alpha_composite(sh); return im
# A
bg=t.sunburst(560,300).convert('RGBA')
c=Image.open(D+'/crown.jpg').convert('RGB').crop((1005,345,1400,790)); c=ImageEnhance.Brightness(c).enhance(1.25); c=ImageEnhance.Color(c).enhance(1.25).resize((320,360),Image.LANCZOS)
card=Image.new('RGBA',(344,384),(255,255,255,255)); card.paste(c,(12,12)); card=card.rotate(5,expand=True,resample=Image.BICUBIC); bg.alpha_composite(card,(150,90))
k=t.make_cutout(D+'/king.jpg',(300,0,1560,810)); k=k.crop(k.getchannel('A').getbbox()); n=Image.new('RGBA',(k.width+24,k.height+24)); n.paste(k,(24,24)); n.putpixel((0,0),(0,0,0,1))
t.place_cutout(bg,n,0.86,20,0,1.05); finish(bg,['"I\'M NOT','A KING"'],'NO KINGS','OCT 2025','thumbnail.jpg',440)
finish(full('tokyo.jpg',(40,0,1060,574),1.55),['WRONG','WAY?'],'TOKYO','OCT 2025','thumbnail_B.jpg',430)
finish(full('meloni.jpg',(330,105,1310,656),1.15),['"I\'LL TAKE','MY CHANCES"'],'TRUMP TO',"ITALY'S PM",'thumbnail_C.jpg',620)
