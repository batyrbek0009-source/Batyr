#!/usr/bin/env python3
"""Render a vertical (1080x1920) Kazakh history-story video.

Layout (top to bottom):
  - blurred, darkened copy of the current picture as the full-screen background
  - header: gold uppercase title + white years line
  - 16:9 picture band with a slow Ken Burns zoom/pan
  - burned-in subtitle chunk (2-4 words) under the picture

Usage:
  python3 render.py plan.json out.mp4

plan.json:
{
  "title": "ӘМІР ТЕМІР",
  "years": "1336–1405",
  "voiceover": "vo.mp3",            # optional
  "music": "music.mp3",             # optional, mixed at -18 dB
  "dash": true,                     # start every subtitle line with "– "
  "scenes": [
    {"image": "img/01.png", "start": 0.0, "end": 4.2,
     "move": "in",                  # in | out | left | right | up | down
     "label": "ИСФАХАН · 1387"},   # optional caption on the picture
    ...
  ],
  "subtitles": [ {"start": 0.0, "end": 1.3, "text": "Кейін қазақ хандары"}, ... ]
}
Paths are relative to plan.json.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
BAND_Y, BAND_H = 620, 608            # 16:9 band (1080x608)
TITLE_Y, YEARS_Y, SUB_Y = 335, 450, 1290
GOLD = (214, 150, 66)
FONT_DIR = "/usr/share/fonts/opentype/inter/"
XFADE = 0.35


def font(name, size):
    for p in (FONT_DIR + name, "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


F_TITLE = font("Inter-ExtraBold.otf", 66)
F_YEARS = font("Inter-Bold.otf", 34)
F_SUB = font("Inter-Bold.otf", 46)
F_LABEL = font("Inter-ExtraBold.otf", 34)


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s + 0.5), int(img.height * s + 0.5)), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def text_center(d, y, txt, f, fill, shadow=True, spacing=0):
    if spacing:
        widths = [d.textlength(c, font=f) for c in txt]
        tw = sum(widths) + spacing * (len(txt) - 1)
        x = (W - tw) / 2
        for c, cw in zip(txt, widths):
            if shadow:
                d.text((x + 3, y + 4), c, font=f, fill=(0, 0, 0, 170))
            d.text((x, y), c, font=f, fill=fill)
            x += cw + spacing
        return
    tw = d.textlength(txt, font=f)
    x = (W - tw) / 2
    if shadow:
        d.text((x + 3, y + 4), txt, font=f, fill=(0, 0, 0, 170))
    d.text((x, y), txt, font=f, fill=fill)


def wrap(d, txt, f, maxw):
    words, lines, cur = txt.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines[:2]


class Scene:
    def __init__(self, spec, base):
        self.s, self.e = spec["start"], spec["end"]
        self.move = spec.get("move", "in")
        self.label = spec.get("label")
        src = Image.open(os.path.join(base, spec["image"])).convert("RGB")
        # band source 15% larger than the band, for zoom/pan room
        self.band = cover(src, int(W * 1.15), int(BAND_H * 1.15))
        bg = cover(src, W // 4, H // 4).filter(ImageFilter.GaussianBlur(10))
        bg = bg.resize((W, H), Image.BILINEAR)
        self.bg = Image.blend(bg, Image.new("RGB", (W, H)), 0.45)

    def band_at(self, t):
        p = min(max((t - self.s) / max(self.e - self.s, 0.01), 0), 1)
        p = p * p * (3 - 2 * p)
        bw, bh = self.band.size
        z = {"in": 1.0 + 0.12 * p, "out": 1.12 - 0.12 * p}.get(self.move, 1.06)
        cw, ch = W / z, BAND_H / z
        cx, cy = bw / 2, bh / 2
        dx, dy = (bw - cw) / 2, (bh - ch) / 2
        off = {"left": (dx * (1 - 2 * p), 0), "right": (-dx * (1 - 2 * p), 0),
               "up": (0, dy * (1 - 2 * p)), "down": (0, -dy * (1 - 2 * p))}.get(self.move, (0, 0))
        x0, y0 = cx - cw / 2 + off[0], cy - ch / 2 + off[1]
        return self.band.transform((W, BAND_H), Image.EXTENT,
                                   (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

    def frame(self, t, title, years):
        im = self.bg.copy()
        im.paste(self.band_at(t), (0, BAND_Y))
        d = ImageDraw.Draw(im, "RGBA")
        text_center(d, TITLE_Y, title, F_TITLE, GOLD, spacing=4)
        text_center(d, YEARS_Y, years, F_YEARS, (255, 255, 255), spacing=3)
        if self.label:
            text_center(d, BAND_Y + BAND_H // 2 - 22, self.label, F_LABEL, (245, 200, 90))
        return im


def main(plan_path, out):
    base = os.path.dirname(os.path.abspath(plan_path))
    plan = json.load(open(plan_path, encoding="utf-8"))
    scenes = [Scene(s, base) for s in plan["scenes"]]
    subs = plan.get("subtitles", [])
    dash = plan.get("dash", True)
    total = max(s.e for s in scenes)
    title, years = plan["title"], plan.get("years", "")

    inputs, filt, maps = [], [], []
    vo, mu = plan.get("voiceover"), plan.get("music")
    if vo:
        inputs += ["-i", os.path.join(base, vo)]
    if mu:
        inputs += ["-stream_loop", "-1", "-i", os.path.join(base, mu)]
    audio = []
    if vo and mu:
        audio = ["-filter_complex", "[2:a]volume=-18dB[m];[1:a][m]amix=inputs=2:duration=first:normalize=0[a]",
                 "-map", "0:v", "-map", "[a]"]
    elif vo or mu:
        audio = ["-map", "0:v", "-map", "1:a"] + (["-af", "volume=-18dB"] if mu and not vo else [])
    cmd = (["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"] + inputs + audio +
           ["-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    n = int(total * FPS)
    for i in range(n):
        t = i / FPS
        cur = next((s for s in scenes if s.s <= t < s.e), scenes[-1])
        im = cur.frame(t, title, years)
        nxt = next((s for s in scenes if s.s > cur.s), None)
        if nxt and t > nxt.s - XFADE:
            a = (t - (nxt.s - XFADE)) / XFADE
            im = Image.blend(im, nxt.frame(t, title, years), a)
        sub = next((s for s in subs if s["start"] <= t < s["end"]), None)
        if sub:
            d = ImageDraw.Draw(im, "RGBA")
            for k, line in enumerate(wrap(d, sub["text"], F_SUB, W - 140)):
                text_center(d, SUB_Y + k * 62, ("– " + line) if dash else line, F_SUB, (255, 255, 255))
        ff.stdin.write(np.asarray(im, dtype=np.uint8).tobytes())
    ff.stdin.close()
    sys.exit(ff.wait())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
