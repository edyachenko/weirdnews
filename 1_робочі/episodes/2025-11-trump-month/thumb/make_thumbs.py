"""Ep. 19 thumbnails A/B/C, real frames only. Run from the repo root with the MPT venv:
   uv run --project ~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo python 1_робочі/episodes/2025-11-trump-month/thumb/make_thumbs.py <out_dir>"""
import os, sys
sys.path.insert(0, "2_пайплайн/pipeline")
import thumb_sunburst as T
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frames"); OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
W, H = 1280, 720

def tags(img, l, r):
    d = ImageDraw.Draw(img); w = T.badge(d, 20, 20, l, T.BRAND_RED); T.badge(d, 20 + w, 20, r, T.BLACK)
    f = ImageFont.truetype(T.BADGE_FONT, 34); tw = round(f.getlength("WEIRD NEWS USA")) + 30
    T.badge(d, W - 20 - tw, 20, "WEIRD NEWS USA", T.BRAND_RED); return img

def hook(img, lines, x, y, size, anchor="ls"):
    d = ImageDraw.Draw(img); f = ImageFont.truetype(T.IMPACT, size)
    for i, (t, c) in enumerate(zip(lines, (T.WHITE, T.YELLOW))):
        d.text((x, y + i * round(size * 1.04)), t, font=f, fill=c, anchor=anchor, stroke_width=round(size * .07), stroke_fill=T.BLACK)

def pad(cut, n=24):
    """Room for the white outline: T crops to the alpha box, so leave near-invisible corner pixels around it."""
    c = cut.crop(cut.getchannel("A").getbbox()); o = Image.new("RGBA", (c.width + 2 * n, c.height + n), (0, 0, 0, 0)); o.paste(c, (n, n))
    o.putpixel((0, 0), (0, 0, 0, 1)); o.putpixel((o.width - 1, 0), (0, 0, 0, 1)); return o

def left_cut(bg, cut, scale, x, y, bright):
    """T.place_cutout anchors bottom-right; convert a wanted top-left position into dx/dy."""
    bb = cut.getchannel("A").getbbox(); w, h = int((bb[2] - bb[0]) * scale), int((bb[3] - bb[1]) * scale)
    T.place_cutout(bg, cut, scale, x - (W - w), y - (H - h), bright)

# A: his exact words; he leans in from the left, blue Air Force One backdrop instead of rays
fr = Image.open(f"{F}/A_af1.png").convert("RGB")
bg = ImageOps.fit(fr.crop((560, 230, 1080, 850)), (W, H)).filter(ImageFilter.GaussianBlur(16))
bg = ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(1.3)).enhance(.62).convert("RGBA")
cut = T.make_cutout(f"{F}/A_af1.png", (0, 290, 700, 1290))
al = cut.getchannel("A"); r, g, b = cut.convert("RGB").split()   # drop the blue screen caught between hair tips
blue = ImageChops.subtract(b, r).point(lambda v: 255 if v > 8 else 0).filter(ImageFilter.MaxFilter(9))
region = Image.new("L", cut.size, 0); region.paste(255, (480, 0, cut.width, 330))
al.paste(0, (0, 0), ImageChops.multiply(blue, region)); al = al.filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(1)); cut.putalpha(al)
left_cut(bg, pad(cut), 1.0, -64, 45, 1.45)
a = bg.convert("RGB"); hook(a, ['"QUIET,', 'PIGGY."'], 1240, 350, 210, "rs"); tags(a, "TO A REPORTER", "NOV 2025").save(f"{OUT}/thumbnail.jpg", quality=94)

# B: the whole scene, no cut-out: bottle in the guest's face
fr = Image.open(f"{F}/B_0.6.png").convert("RGB").crop((0, 222, 480, 492)).resize((W, H), Image.LANCZOS)
fr = ImageEnhance.Contrast(ImageEnhance.Color(fr.filter(ImageFilter.UnsharpMask(4, 90, 2))).enhance(1.2)).enhance(1.08)
sh = Image.linear_gradient("L").resize((W, H)).point(lambda v: max(0, int((v - 140) * 2)))
fr = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), fr, sh.point(lambda v: min(v, 190)))
d = ImageDraw.Draw(fr); f = ImageFont.truetype(T.IMPACT, 150); w1 = d.textlength("HOW MANY ", font=f)
for txt, x, col in (("HOW MANY", 34, T.WHITE), ("WIVES?", 34 + w1, T.YELLOW)):
    d.text((x, 690), txt, font=f, fill=col, anchor="ls", stroke_width=11, stroke_fill=T.BLACK)
tags(fr, "TRUMP TO", "SYRIA'S PRESIDENT").save(f"{OUT}/thumbnail_B.jpg", quality=94)

# C: a number, sunburst, he faces the text
bg = T.sunburst(930, 330).convert("RGBA")
T.place_cutout(bg, pad(T.make_cutout(f"{F}/C_1.6.png", (300, 0, 930, 470))), 1.55, 97, 20, 1.18)
c = bg.convert("RGB"); hook(c, ["5 REPORTERS", "5 INSULTS"], 34, 560, 142); tags(c, "ONE MONTH", "NOV 2025").save(f"{OUT}/thumbnail_C.jpg", quality=94)
