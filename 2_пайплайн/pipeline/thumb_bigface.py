#!/usr/bin/env python3
"""Big-face thumbnails (style 2027-01): a real freeze-frame fills the right half, 2-3 short lines fill the left.

Why: the plain "DUMBEST MONTH YET" cover worked best on the home page, and the direct competitor's monthly hits
use a huge face plus "<MONTH>'S DUMBEST MOMENTS". A hypothesis to test, not a proven winner.

  python3 2_пайплайн/pipeline/thumb_bigface.py --spec 4_доки/channel/thumb_specs/bigface.json [--only 16] [--out DIR]

Spec: {"episodes":[{"id","out_dir","variants":[{"file","frame","box":[x,y,w,h],"lines":[..],"badge","face"?,"cx"?,
"crop_bottom"?,"bright"?,"side"?,"yellow"?}]}]}
`box` is the face box (fractions of the frame). The cutout is made from the real frame by Apple Vision, never generated.
"""
import argparse, json, os, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thumb_sunburst as t

W, H = t.W, t.H


def render(v):
    path = os.path.join(t.ROOT, v["frame"])
    im = Image.open(path)
    fw, fh = im.size
    x, y, w, h = v["box"]
    bottom = v.get("crop_bottom", 0.685)
    half = v.get("half", 1.7) * w
    left, right = max(0, x + w / 2 - half), min(1, x + w / 2 + half)
    top = v.get("crop_top", 0)
    crop = [round(left * fw), round(top * fh), round(right * fw), round(bottom * fh)]
    cut = t.make_cutout(path, crop)
    bb = cut.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    face_px = h * fh
    scale = max(v.get("face", 370) / face_px, 690 / (bb[3] - bb[1]))
    side = v.get("side", "right")
    cx = v.get("cx", 935 if side == "right" else 345)
    bg = t.sunburst(cx, 300).convert("RGBA")
    full = cut.getchannel("A").getbbox()
    face_cx = ((x + w / 2) * fw - crop[0] - full[0]) * scale
    cw, ch = int((full[2] - full[0]) * scale), int((full[3] - full[1]) * scale)
    px = round(cx - face_cx)
    py = min(v.get("top", 18), 9999)
    if py + ch < H:
        py = H - ch
    t.place_cutout(bg, cut, scale, px + cw - W, py + ch - H, v.get("bright", 1.08))
    img = bg.convert("RGB")
    d = ImageDraw.Draw(img)
    lines, maxw = v["lines"], v.get("max_w", 610)
    cap = v.get("cap", 172 if len(lines) == 3 else 215)
    fonts = []
    for s in lines:
        size = 300
        while True:
            f = ImageFont.truetype(t.IMPACT, size)
            b = f.getbbox(s, anchor="ls")
            if b[2] - b[0] <= maxw and f.getbbox("H", anchor="ls")[1] >= -cap:
                break
            size -= 3
        fonts.append((f, -f.getbbox("H", anchor="ls")[1]))
    yy, gap = H - 30, 26
    yellow = v.get("yellow", 1 if len(lines) == 3 else len(lines) - 1)
    for i in reversed(range(len(lines))):
        f, caph = fonts[i]
        tx = 34 if side == "right" else W - 34
        ybase = yy if not (side == "left") else yy - 70      # keep the duration corner free
        d.text((tx, ybase), lines[i], font=f, fill=t.YELLOW if i == yellow else t.WHITE,
               anchor="ls" if side == "right" else "rs", stroke_width=max(8, round(f.size * .06)), stroke_fill=t.BLACK)
        yy -= caph + gap
    if v.get("badge"):
        f = ImageFont.truetype(t.BADGE_FONT, 50)
        bw = round(f.getlength(v["badge"])) + 40
        bx = 24 if side == "right" else W - 24 - bw
        d.rectangle((bx, 24, bx + bw, 96), fill=t.BLACK)
        d.text((bx + 20, 60), v["badge"], font=f, fill=t.WHITE, anchor="lm")
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", required=True)
    ap.add_argument("--only")
    ap.add_argument("--out", help="write <id><file> here instead of the episode folders (preview)")
    a = ap.parse_args()
    for ep in json.load(open(a.spec))["episodes"]:
        if a.only and ep["id"] not in a.only.split(","):
            continue
        for v in ep["variants"]:
            out = os.path.join(a.out, ep["id"] + v["file"]) if a.out else os.path.join(t.ROOT, ep["out_dir"], v["file"])
            if "copy" in v:  # an earlier thumbnail kept as is, taken from git: "<commit>:<episode id>/<file>"
                continue
            render(v).save(out, quality=93)
            print("wrote", out)


if __name__ == "__main__":
    main()
