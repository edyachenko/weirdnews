#!/usr/bin/env python
"""Draw animated infographic overlays on top of a finished episode video.

Works on any rendered mp4 (the working data of an episode need not exist), audio is copied untouched.
Coordinates in the spec are for a 1920x1080 frame; other sizes are scaled automatically.

  python annotate.py --video in.mp4 --spec annotations.json --out out.mp4
  python annotate.py --video in.mp4 --spec annotations.json --preview outdir     # one still per item, fast

Spec: {"items": [ {"t0": 12.0, "t1": 15.5, "type": "...", ...}, ... ]}   (t0/t1 in seconds of the video)

  ring     box:[x,y,w,h]  shape:"ellipse"|"rect"  color:"red"|"yellow"      outlined ring that draws itself on, then pulses
  arrow    from:[x,y]  to:[x,y]  color                                       chunky arrow that grows out of its tail and bobs
  label    text  pos:[x,y]  anchor:"tl|tc|tr|cl|c|cr|bl|bc|br"  style:"red|yellow|black|white"  size  tag  point_to:[x,y]  angle
           pop-in callout; `tag` is a small red caption above it ("HE SAID"), `point_to` adds a leader line + dot
  stamp    text  pos:[x,y] (centre)  angle  size  color                      slams in like a rubber stamp ("NOPE", "CAP")
  spot     box  shape  dim:0..1  feather                                     dims everything but the region
  magnify  src:[x,y,w,h]  dst:[x,y,w,h]  shape:"circle"|"rect"  zoom        magnifier bubble showing a region of the live frame
"""
import argparse
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
try:
    from common import FONT as _FALLBACK_FONT
except Exception:  # noqa: BLE001
    _FALLBACK_FONT = None

REF_W, REF_H = 1920, 1080
IMPACT = "/System/Library/Fonts/Supplemental/Impact.ttf"
FONT_PATH = IMPACT if os.path.exists(IMPACT) else _FALLBACK_FONT
COL = {"red": (228, 8, 0), "yellow": (255, 214, 0), "white": (255, 255, 255), "black": (12, 12, 12)}
SS = 3                                  # supersampling for the little patches


def font(px):
    return ImageFont.truetype(FONT_PATH, max(8, int(px)))


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_out_back(x):
    x = clamp(x)
    c1 = 1.70158
    c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def life(u, dur, tin=0.25, tout=0.22):
    """(progress of the intro 0..1, alpha 0..1) for local time u of an item lasting dur."""
    pin = clamp(u / tin)
    a = pin
    if u > dur - tout:
        a = min(a, clamp((dur - u) / tout))
    return pin, a


def comp(layer, patch, x, y, alpha=1.0):
    """alpha-composite `patch` onto `layer` at (x, y), clipped to the layer."""
    if alpha < 0.999:
        a = patch.split()[-1].point(lambda v: int(v * alpha))
        patch = patch.copy()
        patch.putalpha(a)
    x, y = int(round(x)), int(round(y))
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(layer.width, x + patch.width), min(layer.height, y + patch.height)
    if x1 <= x0 or y1 <= y0:
        return
    sub = patch.crop((x0 - x, y0 - y, x1 - x, y1 - y))
    region = Image.alpha_composite(layer.crop((x0, y0, x1, y1)), sub)
    layer.paste(region, (x0, y0))


def text_outlined(d, xy, text, f, fill, stroke, stroke_fill=(10, 10, 10), anchor="la"):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, anchor=anchor)


class Item:
    def __init__(self, spec, scale):
        self.d = spec
        self.s = scale
        self.t0, self.t1 = float(spec["t0"]), float(spec["t1"])
        self.type = spec["type"]
        self.dur = self.t1 - self.t0
        self._mask = None

    def sc(self, v):
        return v * self.s

    def pt(self, p):
        return (p[0] * self.s, p[1] * self.s)

    def color(self, key="color", default="red"):
        return COL.get(self.d.get(key, default), COL["red"])

    # ---------------------------------------------------------------- ring
    def draw_ring(self, layer, t):
        u = t - self.t0
        pin, a = life(u, self.dur, 0.35, 0.25)
        x, y, w, h = [self.sc(v) for v in self.d["box"]]
        col = self.color()
        stroke = self.sc(9) * (1 + 0.12 * math.sin(2 * math.pi * 2.2 * u)) if pin >= 1 else self.sc(9)
        m = self.sc(34)
        pw, ph = int(w + 2 * m), int(h + 2 * m)
        P = Image.new("RGBA", (pw * SS, ph * SS), (0, 0, 0, 0))
        g = Image.new("RGBA", P.size, (0, 0, 0, 0))
        box = [m * SS, m * SS, (m + w) * SS, (m + h) * SS]
        p = ease_out(pin)
        for target, wid, c in ((g, stroke * SS * 1.8, col + (255,)), (P, stroke * SS + 7 * SS, (255, 255, 255, 255)), (P, stroke * SS, col + (255,))):
            dd = ImageDraw.Draw(target)
            if self.d.get("shape", "ellipse") == "ellipse":
                if p >= 0.999:
                    dd.ellipse(box, outline=c, width=int(wid))
                else:
                    dd.arc(box, -90, -90 + 360 * p, fill=c, width=int(wid))
            else:
                r = self.sc(12) * SS
                if p >= 0.999:
                    dd.rounded_rectangle(box, radius=r, outline=c, width=int(wid))
                else:
                    pts = [(box[0], box[1]), (box[2], box[1]), (box[2], box[3]), (box[0], box[3]), (box[0], box[1])]
                    per = [math.dist(pts[i], pts[i + 1]) for i in range(4)]
                    want, acc, path = p * sum(per), 0.0, [pts[0]]
                    for i in range(4):
                        if acc + per[i] <= want:
                            path.append(pts[i + 1])
                            acc += per[i]
                        else:
                            f = (want - acc) / per[i]
                            path.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f))
                            break
                    if len(path) > 1:
                        dd.line(path, fill=c, width=int(wid), joint="curve")
        g = g.filter(ImageFilter.GaussianBlur(self.sc(9) * SS))
        g.putalpha(g.split()[-1].point(lambda v: int(v * 0.55)))
        out = Image.alpha_composite(g, P).resize((pw, ph), Image.LANCZOS)
        comp(layer, out, x - m, y - m, a)

    # --------------------------------------------------------------- arrow
    def draw_arrow(self, layer, t):
        u = t - self.t0
        pin, a = life(u, self.dur, 0.3, 0.22)
        (x0, y0), (x1, y1) = self.pt(self.d["from"]), self.pt(self.d["to"])
        col = self.color()
        ang = math.atan2(y1 - y0, x1 - x0)
        ux, uy = math.cos(ang), math.sin(ang)
        bob = self.sc(9) * math.sin(2 * math.pi * 2.0 * u) if pin >= 1 else 0.0
        tx, ty = x1 - ux * bob, y1 - uy * bob                      # tip bobs along its axis
        L0 = math.hypot(x1 - x0, y1 - y0)
        L = max(L0 * ease_out(pin), 1.0)
        sx, sy = tx - ux * L, ty - uy * L                           # tail slides out of the tip
        wid, head = self.sc(36), self.sc(88)
        px, py = -uy, ux
        bl = max(L - head * 0.9, 0.0)
        body = [(sx + px * wid / 2, sy + py * wid / 2), (sx + ux * bl + px * wid / 2, sy + uy * bl + py * wid / 2),
                (sx + ux * bl + px * head * 0.62, sy + uy * bl + py * head * 0.62), (tx, ty),
                (sx + ux * bl - px * head * 0.62, sy + uy * bl - py * head * 0.62),
                (sx + ux * bl - px * wid / 2, sy + uy * bl - py * wid / 2), (sx - px * wid / 2, sy - py * wid / 2)]
        xs, ys = [p[0] for p in body], [p[1] for p in body]
        m = self.sc(26)
        bx0, by0 = min(xs) - m, min(ys) - m
        pw, ph = int(max(xs) - min(xs) + 2 * m), int(max(ys) - min(ys) + 2 * m)
        P = Image.new("RGBA", (pw * SS, ph * SS), (0, 0, 0, 0))
        poly = [((px_ - bx0) * SS, (py_ - by0) * SS) for px_, py_ in body]
        sh = Image.new("RGBA", P.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).polygon([(a_ + 8 * SS, b_ + 10 * SS) for a_, b_ in poly], fill=(0, 0, 0, 170))
        sh = sh.filter(ImageFilter.GaussianBlur(5 * SS))
        P.alpha_composite(sh)
        ImageDraw.Draw(P).polygon(poly, fill=col + (255,), outline=(255, 255, 255, 255), width=int(self.sc(6) * SS))
        comp(layer, P.resize((pw, ph), Image.LANCZOS), bx0, by0, a)

    # --------------------------------------------------------------- label
    def _label_patch(self):
        d = self.d
        lines = str(d["text"]).split("\n")
        size = self.sc(d.get("size", 62))
        f = font(size * SS)
        padx, pady = self.sc(26) * SS, self.sc(14) * SS
        bbs = [f.getbbox(l, stroke_width=0) for l in lines]
        tw = max(b[2] - b[0] for b in bbs)
        lh = int(size * SS * 1.04)
        th = lh * len(lines)
        style = d.get("style", "red")
        fill, txt, bar = {"red": (COL["red"], COL["white"], None), "yellow": (COL["yellow"], COL["black"], None),
                          "black": ((12, 12, 12), COL["white"], COL["red"]), "white": (COL["white"], COL["black"], None)}[style]
        bar_w = int(self.sc(14) * SS) if bar else 0
        W_, H_ = int(tw + 2 * padx + bar_w), int(th + 2 * pady)
        tag = d.get("tag")
        tf = font(self.sc(34) * SS)
        tag_h = 0
        if tag:
            tb = tf.getbbox(tag)
            tag_h = int(tb[3] - tb[1] + self.sc(16) * SS)
        mrg = int(self.sc(14) * SS)
        P = Image.new("RGBA", (W_ + 2 * mrg, H_ + tag_h + 2 * mrg), (0, 0, 0, 0))
        dd = ImageDraw.Draw(P)
        sh = Image.new("RGBA", P.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([mrg + 6 * SS, mrg + tag_h + 8 * SS, mrg + W_ + 6 * SS, mrg + tag_h + H_ + 8 * SS], radius=10 * SS, fill=(0, 0, 0, 150))
        P.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * SS)))
        top = mrg + tag_h
        dd.rounded_rectangle([mrg, top, mrg + W_, top + H_], radius=int(self.sc(10) * SS), fill=fill + (255,), outline=(255, 255, 255, 255) if style != "white" else (12, 12, 12, 255), width=int(self.sc(4) * SS))
        if bar:
            dd.rounded_rectangle([mrg, top, mrg + bar_w + 8 * SS, top + H_], radius=int(self.sc(10) * SS), fill=bar + (255,))
        y = top + pady
        for l in lines:
            if style in ("red", "black"):
                text_outlined(dd, (mrg + bar_w + padx, y - f.getbbox(l)[1]), l, f, txt, int(self.sc(2) * SS), (0, 0, 0))
            else:
                dd.text((mrg + bar_w + padx, y - f.getbbox(l)[1]), l, font=f, fill=txt)
            y += lh
        if tag:
            tb = tf.getbbox(tag)
            tw_ = tb[2] - tb[0] + int(self.sc(24) * SS)
            dd.rounded_rectangle([mrg, mrg, mrg + tw_, mrg + tag_h], radius=int(self.sc(7) * SS), fill=COL["red"] + (255,) if style != "red" else (12, 12, 12, 255))
            dd.text((mrg + int(self.sc(12) * SS), mrg + int(self.sc(8) * SS) - tb[1]), tag, font=tf, fill=COL["white"])
        return P, mrg, tag_h

    def draw_label(self, layer, t):
        u = t - self.t0
        pin, a = life(u, self.dur, 0.24, 0.22)
        if not hasattr(self, "_lp"):
            self._lp = self._label_patch()
        P, mrg, tag_h = self._lp
        k = 0.55 + 0.45 * ease_out_back(pin)
        pw, ph = P.size
        out = P.resize((max(2, int(pw * k / SS)), max(2, int(ph * k / SS))), Image.LANCZOS)
        ang = self.d.get("angle", 0)
        if ang:
            out = out.rotate(ang, resample=Image.BICUBIC, expand=True)
        ax, ay = self.pt(self.d["pos"])
        anchor = self.d.get("anchor", "tl")
        w, h = out.size
        bw, bh = (pw / SS) * k, (ph / SS) * k
        fx = {"l": 0.0, "c": 0.5, "r": 1.0}[{"tl": "l", "cl": "l", "bl": "l", "tc": "c", "c": "c", "bc": "c", "tr": "r", "cr": "r", "br": "r"}[anchor]]
        fy = {"t": 0.0, "c": 0.5, "b": 1.0}[{"tl": "t", "tc": "t", "tr": "t", "cl": "c", "c": "c", "cr": "c", "bl": "b", "bc": "b", "br": "b"}[anchor]]
        x, y = ax - w * fx, ay - h * fy
        if self.d.get("point_to"):
            tx, ty = self.pt(self.d["point_to"])
            cx, cy = x + w / 2, y + h / 2 + (tag_h / SS) * k / 2
            ang_ = math.atan2(ty - cy, tx - cx)
            # leader starts at the edge of the box nearest the target
            ex = cx + math.cos(ang_) * min(w / 2 / max(abs(math.cos(ang_)), 1e-3), h / 2 / max(abs(math.sin(ang_)), 1e-3)) * 0.92
            ey = cy + math.sin(ang_) * min(w / 2 / max(abs(math.cos(ang_)), 1e-3), h / 2 / max(abs(math.sin(ang_)), 1e-3)) * 0.92
            ln = ease_out(clamp((u - 0.12) / 0.25))
            lx, ly = ex + (tx - ex) * ln, ey + (ty - ey) * ln
            style = self.d.get("style", "red")
            lc = COL["yellow"] if style == "yellow" else COL["red"]
            m = int(self.sc(30))
            x0, y0 = int(min(ex, lx) - m), int(min(ey, ly) - m)
            L = Image.new("RGBA", (int(abs(lx - ex)) + 2 * m, int(abs(ly - ey)) + 2 * m), (0, 0, 0, 0))
            L2 = L.resize((L.width * 2, L.height * 2))
            dd = ImageDraw.Draw(L2)
            p0, p1 = ((ex - x0) * 2, (ey - y0) * 2), ((lx - x0) * 2, (ly - y0) * 2)
            dd.line([p0, p1], fill=(255, 255, 255, 255), width=int(self.sc(12) * 2))
            dd.line([p0, p1], fill=lc + (255,), width=int(self.sc(7) * 2))
            if ln >= 0.999:
                r = self.sc(13) * 2
                dd.ellipse([p1[0] - r - 3, p1[1] - r - 3, p1[0] + r + 3, p1[1] + r + 3], fill=(255, 255, 255, 255))
                dd.ellipse([p1[0] - r, p1[1] - r, p1[0] + r, p1[1] + r], fill=lc + (255,))
            comp(layer, L2.resize(L.size, Image.LANCZOS), x0, y0, a)
        comp(layer, out, x, y, a)

    # --------------------------------------------------------------- stamp
    def draw_stamp(self, layer, t):
        u = t - self.t0
        d = self.d
        pin, a = life(u, self.dur, 0.08, 0.2)
        size = self.sc(d.get("size", 130))
        f = font(size * SS)
        text = d["text"]
        col = self.color("color", "red")
        tb = f.getbbox(text)
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        padx, pady = int(size * 0.28 * SS), int(size * 0.16 * SS)
        W_, H_ = tw + 2 * padx, th + 2 * pady
        mrg = int(size * 0.2 * SS)
        P = Image.new("RGBA", (W_ + 2 * mrg, H_ + 2 * mrg), (0, 0, 0, 0))
        dd = ImageDraw.Draw(P)
        dd.rounded_rectangle([mrg, mrg, mrg + W_, mrg + H_], radius=int(size * 0.1 * SS), fill=(255, 255, 255, 238), outline=col + (255,), width=int(size * 0.07 * SS))
        dd.rounded_rectangle([mrg + int(size * 0.07 * SS * 1.6), mrg + int(size * 0.07 * SS * 1.6), mrg + W_ - int(size * 0.07 * SS * 1.6), mrg + H_ - int(size * 0.07 * SS * 1.6)], radius=int(size * 0.06 * SS), outline=col + (255,), width=int(size * 0.025 * SS))
        dd.text((mrg + padx - tb[0], mrg + pady - tb[1]), text, font=f, fill=col + (255,))
        slam = 1 + 1.3 * (1 - ease_out(u / 0.16))
        shake = (math.sin(u * 90) * self.sc(5) * clamp(1 - (u - 0.16) / 0.14)) if 0.16 <= u < 0.30 else 0.0
        k = slam / SS
        out = P.resize((int(P.width * k), int(P.height * k)), Image.LANCZOS).rotate(d.get("angle", -8), resample=Image.BICUBIC, expand=True)
        cx, cy = self.pt(d["pos"])
        comp(layer, out, cx - out.width / 2 + shake, cy - out.height / 2, a)

    # ---------------------------------------------------------------- spot
    def apply_spot(self, frame, t):
        u = t - self.t0
        pin, a = life(u, self.dur, 0.3, 0.3)
        if self._mask is None:
            H, W = frame.shape[:2]
            x, y, w, h = [self.sc(v) for v in self.d["box"]]
            m = Image.new("L", (W, H), 0)
            dd = ImageDraw.Draw(m)
            if self.d.get("shape", "ellipse") == "ellipse":
                dd.ellipse([x, y, x + w, y + h], fill=255)
            else:
                dd.rounded_rectangle([x, y, x + w, y + h], radius=int(self.sc(24)), fill=255)
            self._mask = np.asarray(m.filter(ImageFilter.GaussianBlur(self.sc(self.d.get("feather", 55))))).astype(np.float32) / 255.0
        dim = float(self.d.get("dim", 0.55)) * a
        k = 1.0 - dim * (1.0 - self._mask)
        return (frame.astype(np.float32) * k[..., None]).astype(np.uint8)

    # ------------------------------------------------------------- magnify
    def draw_magnify(self, layer, base_img, t):
        u = t - self.t0
        pin, a = life(u, self.dur, 0.3, 0.22)
        sx, sy, sw, sh = [self.sc(v) for v in self.d["src"]]
        dx, dy, dw, dh = [self.sc(v) for v in self.d["dst"]]
        crop = base_img.crop((int(sx), int(sy), int(sx + sw), int(sy + sh))).resize((int(dw * SS), int(dh * SS)), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", crop.size, 0)
        md = ImageDraw.Draw(m)
        circle = self.d.get("shape", "circle") == "circle"
        if circle:
            md.ellipse([0, 0, crop.width - 1, crop.height - 1], fill=255)
        else:
            md.rounded_rectangle([0, 0, crop.width - 1, crop.height - 1], radius=int(self.sc(18) * SS), fill=255)
        crop.putalpha(m)
        bw = int(self.sc(10) * SS)
        mrg = int(self.sc(18) * SS)
        P = Image.new("RGBA", (crop.width + 2 * mrg, crop.height + 2 * mrg), (0, 0, 0, 0))
        sh = Image.new("RGBA", P.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([mrg + 8 * SS, mrg + 10 * SS, mrg + crop.width + 8 * SS, mrg + crop.height + 10 * SS], fill=(0, 0, 0, 170)) if circle else ImageDraw.Draw(sh).rounded_rectangle([mrg + 8 * SS, mrg + 10 * SS, mrg + crop.width + 8 * SS, mrg + crop.height + 10 * SS], radius=18 * SS, fill=(0, 0, 0, 170))
        P.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7 * SS)))
        P.alpha_composite(crop, (mrg, mrg))
        dd = ImageDraw.Draw(P)
        box = [mrg, mrg, mrg + crop.width - 1, mrg + crop.height - 1]
        for wid, c in ((bw + 6 * SS, (255, 255, 255, 255)), (bw, COL["red"] + (255,))):
            if circle:
                dd.ellipse(box, outline=c, width=wid)
            else:
                dd.rounded_rectangle(box, radius=int(self.sc(18) * SS), outline=c, width=wid)
        k = (0.55 + 0.45 * ease_out_back(pin)) / SS
        out = P.resize((int(P.width * k), int(P.height * k)), Image.LANCZOS)
        cxd, cyd = dx + dw / 2, dy + dh / 2
        # connector + ring around the source region
        cxs, cys = sx + sw / 2, sy + sh / 2
        ring = Image.new("RGBA", (int(sw + 40), int(sh + 40)), (0, 0, 0, 0))
        r2 = ring.resize((ring.width * 2, ring.height * 2))
        rd = ImageDraw.Draw(r2)
        bb = [20 * 2, 20 * 2, (20 + sw) * 2, (20 + sh) * 2]
        rd.ellipse(bb, outline=(255, 255, 255, 255), width=int(self.sc(11) * 2))
        rd.ellipse(bb, outline=COL["red"] + (255,), width=int(self.sc(6) * 2))
        comp(layer, r2.resize(ring.size, Image.LANCZOS), sx - 20, sy - 20, a)
        ang = math.atan2(cyd - cys, cxd - cxs)
        p0 = (cxs + math.cos(ang) * sw / 2, cys + math.sin(ang) * sh / 2)
        p1 = (cxd - math.cos(ang) * dw / 2, cyd - math.sin(ang) * dh / 2)
        mm = 20
        x0, y0 = int(min(p0[0], p1[0]) - mm), int(min(p0[1], p1[1]) - mm)
        Ln = Image.new("RGBA", (int(abs(p1[0] - p0[0])) + 2 * mm, int(abs(p1[1] - p0[1])) + 2 * mm), (0, 0, 0, 0))
        L2 = Ln.resize((Ln.width * 2, Ln.height * 2))
        ld = ImageDraw.Draw(L2)
        a0, a1 = ((p0[0] - x0) * 2, (p0[1] - y0) * 2), ((p1[0] - x0) * 2, (p1[1] - y0) * 2)
        ld.line([a0, a1], fill=(255, 255, 255, 255), width=int(self.sc(10) * 2))
        ld.line([a0, a1], fill=COL["red"] + (255,), width=int(self.sc(5) * 2))
        comp(layer, L2.resize(Ln.size, Image.LANCZOS), x0, y0, a)
        comp(layer, out, cxd - out.width / 2, cyd - out.height / 2, a)


ORDER = {"spot": 0, "magnify": 1, "ring": 2, "arrow": 3, "label": 4, "stamp": 5}


def load_items(spec_path, W):
    spec = json.load(open(spec_path, encoding="utf-8"))
    s = W / REF_W
    items = [Item(d, s) for d in spec["items"]]
    for it in items:
        if it.type not in ORDER:
            raise SystemExit(f"unknown overlay type: {it.type}")
        if it.t1 <= it.t0:
            raise SystemExit(f"bad time range: {it.d}")
    return sorted(items, key=lambda i: (ORDER[i.type], i.t0))


def render_frame(frame, t, active):
    for it in active:
        if it.type == "spot":
            frame = it.apply_spot(frame, t)
    base = Image.fromarray(frame)
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    for it in active:
        if it.type == "magnify":
            it.draw_magnify(layer, base, t)
        elif it.type == "ring":
            it.draw_ring(layer, t)
        elif it.type == "arrow":
            it.draw_arrow(layer, t)
        elif it.type == "label":
            it.draw_label(layer, t)
        elif it.type == "stamp":
            it.draw_stamp(layer, t)
    return np.asarray(Image.alpha_composite(base.convert("RGBA"), layer).convert("RGB"))


def probe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate", "-of", "csv=p=0", video],
                       capture_output=True, text=True).stdout.strip().split(",")
    n, dnm = r[2].split("/")
    return int(r[0]), int(r[1]), float(n) / float(dnm)


def read_frame(video, t, W, H):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(H, W, 3).copy()


def preview(video, spec_path, outdir):
    W, H, fps = probe(video)
    items = load_items(spec_path, W)
    os.makedirs(outdir, exist_ok=True)
    paths = []
    for i, it in enumerate(sorted(items, key=lambda x: x.t0)):
        t = it.t0 + min(1.1, it.dur * 0.55)
        act = [x for x in items if x.t0 <= t < x.t1]
        # an item of the same group overlapping in time may need its own intro: show the frame as it would be rendered
        fr = render_frame(read_frame(video, t, W, H), t, act)
        p = os.path.join(outdir, f"{i:02d}_{it.type}_{it.t0:07.2f}.png")
        Image.fromarray(fr).save(p)
        paths.append((it, p))
    return paths


def process(video, spec_path, out, crf=18, preset="medium", progress=True):
    W, H, fps = probe(video)
    items = load_items(spec_path, W)
    reader = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    writer = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{fps}", "-i", "-", "-i", video,
                               "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-threads", "3", "-crf", str(crf), "-preset", preset, "-pix_fmt", "yuv420p",
                               "-colorspace", "smpte170m", "-color_primaries", "smpte170m", "-color_trc", "bt709", "-color_range", "tv",
                               "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    fsize = W * H * 3
    idx, drawn = 0, 0
    while True:
        buf = reader.stdout.read(fsize)
        if len(buf) < fsize:
            break
        t = idx / fps
        act = [it for it in items if it.t0 <= t < it.t1]
        if act:
            fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
            writer.stdin.write(render_frame(fr, t, act).tobytes())
            drawn += 1
        else:
            writer.stdin.write(buf)
        idx += 1
        if progress and idx % 900 == 0:
            print(f"  {idx / fps:6.1f}s  ({drawn} frames with overlays)", flush=True)
    writer.stdin.close()
    writer.wait()
    reader.wait()
    print(f"done: {idx} frames, {drawn} with overlays -> {out}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out")
    ap.add_argument("--preview", help="directory: write one still per item instead of rendering")
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--preset", default="medium")
    a = ap.parse_args()
    if a.preview:
        for it, p in preview(a.video, a.spec, a.preview):
            print(p)
    else:
        if not a.out:
            raise SystemExit("--out is required")
        process(a.video, a.spec, a.out, a.crf, a.preset)
