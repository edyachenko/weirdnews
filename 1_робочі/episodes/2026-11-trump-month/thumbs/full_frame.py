"""Variant C: the real frame itself, no cutout. Run from the repo root with the MPT project."""
import sys; sys.path.insert(0,'2_пайплайн/pipeline')
from thumb_sunburst import *
D='1_робочі/episodes/2026-11-trump-month/thumbs/'
im=Image.open(D+'16_dana_gesture.jpg').convert('RGB').crop((500,30,1920,829)).resize((W,H),Image.LANCZOS)
im=ImageEnhance.Color(ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.1)).enhance(1.12)).enhance(1.15).filter(ImageFilter.UnsharpMask(1.5,70,3))
g=Image.new('L',(1,H)); [g.putpixel((0,y),max(0,min(215,int((y-330)*0.75)))) for y in range(H)]
im=Image.composite(Image.new('RGB',(W,H),(60,0,0)),im,g.resize((W,H)))
draw_hook(im,["NEW PRESS","SECRETARY?!"],760)
d=ImageDraw.Draw(im); w=badge(d,20,20,"CAGE FIGHT",BRAND_RED); badge(d,20+w,20,"BOSS",BLACK)
f=ImageFont.truetype(BADGE_FONT,34); tw=round(f.getlength("WEIRD NEWS USA"))+30; badge(d,W-20-tw,20,"WEIRD NEWS USA",BRAND_RED)
im.save('3_продакшн/16_Trump_November_2026/thumbnail_C.jpg',quality=94)
