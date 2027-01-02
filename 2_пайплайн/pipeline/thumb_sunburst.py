#!/usr/bin/env python3
"""Sunburst thumbnails: red rays, a keylined cutout of a REAL freeze-frame, a huge two-line hook.

An earlier note credited this style with the ~4.8k views of ep. 7; the live cover there was a different one, so the
style is unproven. The cutout is made locally with Apple Vision (cutout.swift),
so no API and no credits; the face is always a real frame, never generated (CLAUDE.md rule 5).

  python3 2_пайплайн/pipeline/thumb_sunburst.py --spec 4_доки/channel/thumb_specs/promise_vs_fact.json [--only 13]

Spec (JSON): {"episodes": [{"id", "out_dir", "frame", "crop"?, "scale", "dx", "dy", "burst": [x, y],
"badge": [red_text, black_text], "variants": [{"file", "hook": [line1, line2]}]}]}
Paths are relative to the repo root. `scale`/`dx`/`dy` place the cutout's alpha bounding box,
anchored to the bottom-right corner of the 1280x720 canvas.
"""
import argparse
import hashlib
import json
import math
import os
import subprocess
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

W, H = 1280, 720
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(os.path.expanduser("~"), ".cache", "weirdnews")
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
MPT = os.environ.get("WEIRDNEWS_MPT_DIR") or os.path.expanduser("~/pet-projects/weirdnews-mpt/MoneyPrinterTurbo")
BADGE_FONT = os.path.join(MPT, "resource", "fonts", "BeVietnamPro-Bold.ttf")

RED, DARK = (217, 0, 0), (104, 0, 0)
WHITE, YELLOW, BLACK, BRAND_RED = (255, 255, 255), (255, 212, 0), (0, 0, 0), (214, 32, 42)


def cutout_bin():
    exe = os.path.join(CACHE, "cutout")
    src = os.path.join(HERE, "cutout.swift")
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(["swiftc", "-O", src, "-o", exe], check=True)
    return exe


def make_cutout(frame, crop):
    """RGBA cutout of the main person; cached by frame bytes + crop."""
    img = Image.open(frame).convert("RGB")
    if crop:
        img = img.crop(tuple(crop))
    key = hashlib.sha1(img.tobytes() + repr(img.size).encode()).hexdigest()[:16]
    out = os.path.join(CACHE, f"cut_{key}.png")
    if not os.path.exists(out):
        os.makedirs(CACHE, exist_ok=True)
        tmp = os.path.join(CACHE, f"src_{key}.png")
        img.save(tmp)
        subprocess.run([cutout_bin(), tmp, out], check=True, stderr=subprocess.DEVNULL)
    cut = Image.open(out).convert("RGBA")
    # tighten the matte slightly so no background fringe survives the white keyline
    alpha = cut.getchannel("A").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    cut.putalpha(alpha)
    return cut


def sunburst(cx, cy, rays=18):
    s = 2
    im = Image.new("RGB", (W * s, H * s), DARK)
    d = ImageDraw.Draw(im)
    reach = math.hypot(W, H) * s
    for i in range(rays):
        a0 = 2 * math.pi * i / rays
        a1 = a0 + math.pi / rays
        d.polygon([(cx * s, cy * s),
                   (cx * s + reach * math.cos(a0), cy * s + reach * math.sin(a0)),
                   (cx * s + reach * math.cos(a1), cy * s + reach * math.sin(a1))], fill=RED)
    im = im.resize((W, H), Image.LANCZOS)
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((cx - 430, cy - 430, cx + 430, cy + 430), fill=95)
    mask = mask.filter(ImageFilter.GaussianBlur(150))
    im = Image.composite(Image.new("RGB", (W, H), (255, 70, 50)), im, mask)
    edge = Image.new("L", (W, H), 0)
    ImageDraw.Draw(edge).ellipse((-250, -200, W + 250, H + 200), fill=255)
    edge = edge.filter(ImageFilter.GaussianBlur(180))
    return Image.composite(im, Image.new("RGB", (W, H), (40, 0, 0)), ImageChops.add(edge, Image.new("L", (W, H), 90)))


def place_cutout(bg, cut, scale, dx, dy, bright=1.0):
    cut = cut.crop(cut.getchannel("A").getbbox())
    cut = cut.resize((int(cut.width * scale), int(cut.height * scale)), Image.LANCZOS)
    rgb = ImageEnhance.Brightness(cut.convert("RGB")).enhance(bright)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.08)
    rgb = ImageEnhance.Color(rgb).enhance(1.12).filter(ImageFilter.UnsharpMask(1.2, 60, 3))
    cut = Image.merge("RGBA", (*rgb.split(), cut.getchannel("A")))
    x, y = W - cut.width + dx, H - cut.height + dy
    alpha = cut.getchannel("A")
    keyline = alpha.filter(ImageFilter.GaussianBlur(11)).point(lambda v: 255 if v > 6 else 0).filter(ImageFilter.GaussianBlur(1.4))
    shadow = Image.new("RGBA", cut.size, (0, 0, 0, 0))
    pad = 30
    canvas = Image.new("RGBA", (cut.width + 2 * pad, cut.height + 2 * pad), (0, 0, 0, 0))
    sh_mask = Image.new("L", canvas.size, 0)
    sh_mask.paste(keyline, (pad, pad))
    sh_mask = sh_mask.filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.55))
    canvas.paste(Image.new("RGBA", canvas.size, (0, 0, 0, 255)), (0, 0), sh_mask)
    bg.alpha_composite(canvas, (x - pad + 7, y - pad + 9))
    line = Image.new("RGBA", cut.size, (255, 255, 255, 255))
    line.putalpha(keyline)
    bg.alpha_composite(line, (x, y))
    bg.alpha_composite(cut, (x, y))


def fit_font(lines, max_w, top=250, floor=70):
    for size in range(top, floor, -4):
        font = ImageFont.truetype(IMPACT, size)
        if max(font.getlength(t) for t in lines) <= max_w:
            return font, size
    return ImageFont.truetype(IMPACT, floor), floor


def draw_hook(img, lines, max_w=700):
    font, size = fit_font(lines, max_w)
    stroke = max(8, round(size * 0.07))
    d = ImageDraw.Draw(img)
    step = round(size * 1.02)
    y = H - 22
    for text, color in zip(reversed(lines), (YELLOW, WHITE)):
        d.text((34, y), text, font=font, fill=color, anchor="ls", stroke_width=stroke, stroke_fill=BLACK)
        y -= step


def badge(d, x, y, text, fill, size=34):
    font = ImageFont.truetype(BADGE_FONT, size)
    w = round(font.getlength(text)) + 30
    h = size + 22
    d.rectangle((x, y, x + w, y + h), fill=fill)
    d.text((x + 15, y + h / 2), text, font=font, fill=WHITE, anchor="lm")
    return w


def render(ep, variant, cut):
    bg = sunburst(*ep.get("burst", (900, 330))).convert("RGBA")
    place_cutout(bg, cut, ep["scale"], ep.get("dx", 0), ep.get("dy", 0), ep.get("bright", 1.0))
    img = bg.convert("RGB")
    draw_hook(img, variant["hook"], variant.get("max_w", 700))
    d = ImageDraw.Draw(img)
    left, right = ep["badge"]
    w = badge(d, 20, 20, left, BRAND_RED)
    badge(d, 20 + w, 20, right, BLACK)
    tag = "WEIRD NEWS USA"
    font = ImageFont.truetype(BADGE_FONT, 34)
    tw = round(font.getlength(tag)) + 30
    badge(d, W - 20 - tw, 20, tag, BRAND_RED)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--only", help="episode id from the spec, e.g. 13")
    args = ap.parse_args()
    spec = json.load(open(os.path.join(ROOT, args.spec) if not os.path.isabs(args.spec) else args.spec))
    for ep in spec["episodes"]:
        if args.only and ep["id"] != args.only:
            continue
        cut = make_cutout(os.path.join(ROOT, ep["frame"]), ep.get("crop"))
        for v in ep["variants"]:
            out = os.path.join(ROOT, ep["out_dir"], v["file"])
            render(ep, v, cut).save(out, quality=94)
            print("wrote", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    sys.exit(main())
