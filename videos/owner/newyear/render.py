#!/usr/bin/env python3
"""Render the owner's New-Year dialogue video (Yusuf & Sami) in the style of his Christmas video:
blue radial background, flat cartoon cutouts, Amiri captions synced to the voice.
Usage: python3 render.py [--check]"""
import json, os, subprocess, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
FONT_DIR = os.environ.get("AMIRI_DIR", "/tmp/claude-0/-home-claude-hadith-reels-/53756b77-f360-5eaa-a811-032e0b38db51/scratchpad/fonts")
FB = os.path.join(FONT_DIR, "Amiri-700.ttf")
FLAT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
LEAD, GAP, END = 0.35, 0.40, 2.8

YUSUF, SAMI = "يوسف", "سامي"
# (line no, speaker)
LINES = [(1, YUSUF), (2, SAMI), (3, YUSUF), (4, SAMI), (5, YUSUF), (6, SAMI), (7, SAMI), (8, YUSUF),
         (9, SAMI), (10, YUSUF), (11, SAMI), (12, YUSUF), (13, SAMI)]
# visual per line: image, extra
VIS = {1: "pair_back", 2: "paper", 3: "calendar", 4: "medina", 5: "pair_talk", 6: "book", 7: "book",
       8: "coffee", 9: "coffee", 10: "sign", 11: "sign", 12: "handshake", 13: "handshake"}
BADGE = {4: ("سنن أبي داود", "١١٣٤"), 6: ("سورة الفرقان", "٧٢"), 7: ("صحيح البخاري", "٩٥٢"), 9: ("سورة الممتحنة", "٨")}
CHIP = {YUSUF: (128, 24, 40), SAMI: (85, 107, 47)}

def font(path, size):
    return ImageFont.truetype(path, size)

def cutout(path):
    im = Image.open(path).convert("RGB")
    a = np.asarray(im).astype(int)
    white = (a.min(axis=2) > 232) & ((a.max(axis=2) - a.min(axis=2)) < 22)
    lab, n = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    alpha = np.where(bg, 0, 255).astype(np.uint8)
    am = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(1.2))
    out = im.convert("RGBA"); out.putalpha(am)
    bb = out.getbbox()
    return out.crop(bb)

def radial(c_in, c_out):
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H * 0.45) / (H * 0.6)) ** 2)
    d = np.clip(d, 0, 1)[..., None]
    arr = np.array(c_in) * (1 - d) + np.array(c_out) * d
    return Image.fromarray(arr.astype(np.uint8), "RGB")

def ease(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def wrap(draw, text, f, maxw):
    words = text.split(); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=f, direction="rtl") <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def text_center(img, text, cy, f, fill="white", maxw=940, shadow=True, stroke=0, stroke_fill="black", spacing=1.25):
    d = ImageDraw.Draw(img)
    lines = wrap(d, text, f, maxw)
    lh = f.size * spacing
    y0 = cy - lh * (len(lines) - 1) / 2
    if shadow:
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        for i, ln in enumerate(lines):
            sd.text((W / 2 + 3, y0 + i * lh + 5), ln, font=f, fill=(0, 0, 40, 150), anchor="mm", direction="rtl")
        sh = sh.filter(ImageFilter.GaussianBlur(6)); img.alpha_composite(sh)
    for i, ln in enumerate(lines):
        d.text((W / 2, y0 + i * lh), ln, font=f, fill=fill, anchor="mm", direction="rtl", stroke_width=stroke, stroke_fill=stroke_fill)
    return lines

def chunks(words, line_end):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        punct = w["text"][-1] in "،.؟!:"
        if (len(cur) >= 4 and punct) or len(cur) >= 5 or (punct and len(cur) >= 2) or i == len(words) - 1:
            out.append(cur); cur = []
    res = []
    for i, c in enumerate(out):
        st = c[0]["start"]
        en = out[i + 1][0]["start"] if i + 1 < len(out) else line_end
        txt = " ".join(w["text"] for w in c).strip()
        res.append((st, en, txt))
    return res

def main():
    check = "--check" in sys.argv
    meta = json.load(open(os.path.join(HERE, "audio/words.json")))
    imgs = {k: cutout(os.path.join(HERE, "img", k + ".png")) for k in set(VIS.values())}
    bg_blue = radial((33, 136, 230), (10, 60, 158)).convert("RGBA")
    bg_sun = radial((255, 170, 90), (190, 70, 110)).convert("RGBA")
    f_cap, f_title, f_chip = font(FB, 84), font(FB, 120), font(FB, 46)
    f_badge1, f_badge2 = font(FB, 34), font(FB, 44)
    f_sign = font(FB, 76)

    # timeline
    t = LEAD; items = []
    for n, spk in LINES:
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                             os.path.join(HERE, f"audio/l{n:02d}.mp3")]).decode())
        items.append(dict(n=n, spk=spk, start=t, dur=dur, end=t + dur))
        t += dur + GAP
    total = t - GAP + 0.5 + END
    for it in items:
        it["caps"] = [(it["start"] + a, it["start"] + b, x) for a, b, x in chunks(meta[str(it["n"])]["words"], it["dur"] + GAP)]
    # scene (visual) spans
    for i, it in enumerate(items):
        it["vis_end"] = items[i + 1]["start"] if i + 1 < len(items) else total - END
    vis_start = {}
    for it in items:
        v = VIS[it["n"]]
        prev = [x for x in items if x["n"] == it["n"] - 1]
        if prev and VIS[prev[0]["n"]] == v:
            it["vstart"] = prev[0]["vstart"]
        else:
            it["vstart"] = it["start"] - (LEAD if it["n"] == 1 else GAP)

    # audio
    sr = 44100
    track = np.zeros(int(total * sr) + sr, dtype=np.float32)
    for it in items:
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", os.path.join(HERE, f"audio/l{it['n']:02d}.mp3"),
                                       "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"])
        a = np.frombuffer(raw, dtype=np.float32); s = int(it["start"] * sr)
        track[s:s + len(a)] += a
    track = track[:int(total * sr)]
    wav = os.path.join(HERE, "_track.f32")
    track.tofile(wav)

    def frame(tt):
        cur = None
        for it in items:
            if it["start"] - GAP - 0.01 <= tt:
                cur = it
        endcard = tt >= total - END
        bg = bg_sun if (cur and cur["n"] >= 12) else bg_blue
        img = bg.copy()
        if endcard:
            text_center(img, "تابِعنا للمزيد من هذه المواضيع", 330, font(FB, 78))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle((W / 2 - 170, 430, W / 2 + 170, 530), radius=50, fill="white")
            d.text((W / 2, 478), "تابِعنا", font=font(FB, 56), fill=(13, 71, 161), anchor="mm", direction="rtl")
            d.text((W / 2, 585), "@hadithdaily.bukhari", font=font(FLAT, 34), fill="white", anchor="mm")
            pic = imgs["pair_talk"]; k = ease((tt - (total - END)) / 0.4)
            sc = 900 / pic.width * (0.92 + 0.08 * k); p = pic.resize((int(pic.width * sc), int(pic.height * sc)))
            img.alpha_composite(p, (int(W / 2 - p.width / 2), int(1840 - p.height)))
            return img.convert("RGB")
        if cur is None:
            cur = items[0]
        # picture
        v = VIS[cur["n"]]; pic = imgs[v]
        local = tt - cur["vstart"]; span = max(0.1, cur["vis_end"] - cur["vstart"])
        pop = ease(local / 0.35)
        zoom = 1.0 + min(0.07, 0.006 * local)
        maxw, maxh = (940, 1000) if v not in ("paper", "sign", "calendar", "book") else (820, 820)
        base = min(maxw / pic.width, maxh / pic.height)
        sc = base * zoom * (0.9 + 0.1 * pop)
        p = pic.resize((max(1, int(pic.width * sc)), max(1, int(pic.height * sc))), Image.LANCZOS)
        if v == "paper":
            # flip halfway through the line
            mid = cur["start"] + cur["dur"] * 0.45
            ph = (tt - (mid - 0.25)) / 0.5
            sx = abs(math.cos(math.pi * max(0, min(1, ph))))
            label = "مناسبة اجتماعية" if ph < 0.5 else "عيدٌ يعود كلَّ عام"
            pp = p.copy(); dd = ImageDraw.Draw(pp)
            fl = font(FB, int(p.width / 9))
            for i, ln in enumerate(wrap(dd, label, fl, p.width * 0.75)):
                dd.text((p.width / 2, p.height * 0.45 + i * fl.size * 1.3), ln, font=fl, fill=(40, 40, 60), anchor="mm", direction="rtl")
            p = pp.resize((max(1, int(pp.width * max(0.02, sx))), pp.height))
        if v == "calendar":
            pp = p.copy(); dd = ImageDraw.Draw(pp)
            dd.text((p.width * 0.33, p.height * 0.47), "٣١", font=font(FB, int(p.width / 4.5)), fill=(200, 30, 40), anchor="mm")
            dd.text((p.width * 0.33, p.height * 0.66), "ديسمبر", font=font(FB, int(p.width / 13)), fill=(60, 60, 70), anchor="mm", direction="rtl")
            p = pp
        if v == "sign":
            names = ["مناسبة اجتماعية", "سهرة مع الأصدقاء", "احتفال عام"]
            s0 = cur["vstart"]; idx = int(max(0, tt - s0) / 2.2) % len(names)
            pp = p.copy(); dd = ImageDraw.Draw(pp)
            dd.text((p.width / 2, p.height * 0.29), names[idx], font=font(FB, int(p.width / 11)), fill=(70, 40, 20), anchor="mm", direction="rtl")
            p = pp
        y_bottom = 1830
        img.alpha_composite(p, (int(W / 2 - p.width / 2), int(y_bottom - p.height)))
        # title on the opening line
        if cur["n"] == 1:
            text_center(img, "رأس السنة", 250, f_title, fill="white", stroke=3, stroke_fill=(10, 40, 110))
            text_center(img, "اجتماعي أم ديني؟", 395, f_title, fill=(255, 225, 40), stroke=3, stroke_fill=(10, 40, 110))
            cap_y = 600
        else:
            cap_y = 400
        # badge
        if cur["n"] in BADGE:
            d = ImageDraw.Draw(img); cx, cy, r = W / 2, 170, 92
            glow = Image.new("RGBA", img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
            gd.ellipse((cx - r - 18, cy - r - 18, cx + r + 18, cy + r + 18), fill=(255, 255, 255, 150))
            img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill="white", outline=(13, 71, 161), width=4)
            a, b = BADGE[cur["n"]]
            d.text((cx, cy - 22), a, font=f_badge1, fill=(13, 50, 120), anchor="mm", direction="rtl")
            d.text((cx, cy + 28), b, font=f_badge2, fill=(13, 50, 120), anchor="mm", direction="rtl")
            cap_y = 400
        # caption chunk
        for it in items:
            for a, b, x in it["caps"]:
                if a - 0.05 <= tt < b and it["start"] - 0.05 <= tt:
                    k = ease((tt - a + 0.05) / 0.15)
                    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
                    lines = text_center(layer, x, cap_y, f_cap)
                    if k < 1:
                        al = layer.getchannel("A").point(lambda v: int(v * k)); layer.putalpha(al)
                    img.alpha_composite(layer)
                    # speaker chip
                    spk = it["spk"]; d = ImageDraw.Draw(img)
                    cy = cap_y + f_cap.size * 1.25 * (len(lines) - 1) / 2 + 105
                    tw = d.textlength(spk, font=f_chip, direction="rtl")
                    d.rounded_rectangle((W / 2 - tw / 2 - 30, cy - 34, W / 2 + tw / 2 + 30, cy + 34), radius=34, fill=CHIP[spk] + (235,))
                    d.text((W / 2, cy - 2), spk, font=f_chip, fill="white", anchor="mm", direction="rtl")
        return img.convert("RGB")

    if check:
        os.makedirs(os.path.join(HERE, "_check"), exist_ok=True)
        for it in items:
            tt = it["start"] + it["dur"] * 0.6
            frame(tt).save(os.path.join(HERE, "_check", f"l{it['n']:02d}.jpg"), quality=85)
        frame(items[1]["start"] + items[1]["dur"] * 0.2).save(os.path.join(HERE, "_check", "paper_front.jpg"))
        frame(total - 1).save(os.path.join(HERE, "_check", "end.jpg"))
        frame(0.0).save(os.path.join(HERE, "_check", "first.jpg"))
        print(f"total {total:.1f}s"); return
    out = os.path.join(HERE, "newyear.mp4")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", wav,
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "23", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    nfr = int(total * FPS)
    for i in range(nfr):
        p.stdin.write(frame(i / FPS).tobytes())
        if i % 300 == 0: print(f"frame {i}/{nfr}", flush=True)
    p.stdin.close(); p.wait(); os.remove(wav)
    print(f"ok {out} {total:.1f}s")

if __name__ == "__main__":
    main()
