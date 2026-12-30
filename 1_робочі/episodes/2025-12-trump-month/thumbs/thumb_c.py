"""Variant C: real facade lettering behind instead of rays, real cutout in front (uses thumb_sunburst's functions)."""
import sys; sys.path.insert(0,'2_пайплайн/pipeline')
from thumb_sunburst import *
E=os.path.join(ROOT,'1_робочі/episodes/2025-12-trump-month/')
S=E+'stories/trump_kennedy_center/stills/'
bg=Image.open(S+'facade_letters_pbs.jpg').convert('RGB').crop((150,250,1430,970))
bg=ImageEnhance.Contrast(ImageEnhance.Brightness(bg).enhance(0.95)).enhance(1.25)
r=Image.new('RGB',bg.size,(190,0,0)); bg=Image.blend(bg,ImageChops.multiply(bg,Image.new('RGB',bg.size,(255,120,110))),0.55).convert('RGBA')
cut=make_cutout(S+'trump_oval_brows_fox.jpg',[220,40,920,560])
place_cutout(bg,cut,1.18,40,20,1.1)
im=bg.convert('RGB'); draw_hook(im,['HIS NAME.','"SURPRISED"'],640); d=ImageDraw.Draw(im)
w=badge(d,20,20,"TRUMP'S MONTH",BRAND_RED); badge(d,20+w,20,'DEC 2025',BLACK)
f=ImageFont.truetype(BADGE_FONT,34); t='WEIRD NEWS USA'; badge(d,W-50-round(f.getlength(t)),20,t,BRAND_RED)
im.save(os.path.join(ROOT,'3_продакшн/18_Trump_December_2025/thumbnail_C.jpg'),quality=94)
