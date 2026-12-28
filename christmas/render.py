#!/usr/bin/env python3
"""Flat-cartoon explainer reel: blue gradient, faceless characters, white text synced to the voice.
  render.py            -> reel.mp4 + cover.jpg      render.py --check -> check.jpg contact sheet"""
import os, sys, subprocess, math, bisect
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1080, 1920, 30
GAP = 0.45
F = lambda s: ImageFont.truetype("Amiri-Bold.ttf", s, layout_engine=ImageFont.Layout.RAQM)
RTL = dict(direction="rtl", language="ar")
S = "صلى الله عليه وسلم"

# clip -> [(time in clip, text)]   times come from the speech word timings
TEXT = {
 1: [(0, "#TITLE"), (1.88, "بيجي نفس السؤال:"), (3.36, "أهنّي؟"), (4.24, "أشارك؟"), (5.16, "أحط شجرة؟"),
     (6.4, "الجواب عند جمهور كبار علماء الإسلام"), (8.88, "واضح وما فيه لبس"), (11.0, "خليني أحكيلك ليش")],
 2: [(0, "الكريسماس مش مجرد احتفال اجتماعي"), (2.52, "بالأضواء والهدايا"), (4.2, "هو بجوهره عيد ديني"),
     (6.4, "يحتفل بعقيدة مختلفة جذرياً"), (8.72, "عن عقيدة التوحيد اللي إحنا عليها"),
     (11.16, "وشجرة الميلاد نفسها مش ديكور بريء"), (14.08, "النجمة اللي فوقها رمز ديني"),
     (16.4, "وأصل الاحتفال مرتبط بطقوس وعقائد"), (19.28, "بعيدة عن الإسلام")],
 3: [(0, "الأصل عند شيخ الإسلام ابن تيمية"), (2.72, "في كتابه «اقتضاء الصراط المستقيم»"),
     (6.12, "الأعياد مش شكليات"), (8.28, "هي من أخص ما يميز الأديان عن بعضها"), (11.68, "قال رحمه الله عن العيد:"),
     (14.04, "«المُوافَقَةُ في بَعضِ فُروعِهِ"), (16.44, "مُوافَقَةٌ في بَعضِ شُعَبِ الكُفر»"),
     (19.52, "يعني المشاركة مش حياد"), (22.0, "هي انحياز")],
 4: [(0, "الشيخ عبد العزيز بن باز رحمه الله"), (2.48, "كان واضح تماماً:"), (4.56, "«لا يجوز للمسلم ولا المسلمة"),
     (6.96, "مشاركة النصارى في أعيادهم"), (9.48, "بل يجب ترك ذلك»"), (11.28, "وما اكتفى بهيك، قال:"),
     (13.4, "«ولا تجوز المساعدة في ذلك بأي شيء"), (16.8, "لا بالشاي ولا بالقهوة»"),
     (18.72, "لأن المشاركة تعاون"), (20.68, "على أمر مخالف للشرع")],
 5: [(0, "وبخصوص التهنئة بالذات"), (2.0, "الإمام ابن القيم كان حاسم، قال:"), (5.32, "«وأمّا التهنئةُ بشعائرِ الكفرِ المُختَصّةِ به"),
     (8.8, "فحرامٌ بالاتفاق»"), (10.88, "ومثّل لها بمن يقول لهم:"), (13.2, "«عيد مبارك عليك»"),
     (14.92, "واعتبرها أعظم إثماً عند الله"), (17.6, "من التهنئة بمعاصي ثانية"),
     (20.0, "هاد كلام إمام من أئمة أهل السنة"), (22.68, "مش رأي متشدد عابر")],
 6: [(0, "النبي " + S), (2.4, "لما وصل المدينة ولقى أهلها"), (4.56, "بيحتفلوا بيومين من أيام الجاهلية"), (7.28, "قال لهم:"),
     (8.24, "«إنَّ اللهَ قد أبدَلَكُم بهما خيرًا منهما"), (12.36, "يومَ الفِطرِ ويومَ الأضحى»"),
     (14.72, "يعني المسلم عنده هويته الخاصة"), (17.2, "وعيداه المحددان"), (18.96, "وما بحتاج يستعير من غيره"), (20.88, "ولا يذوب فيه")],
 7: [(0, "هاد مو كلام عن كره حدا"), (1.76, "أو إساءة لحدا"), (3.24, "هاد كلام عن حفظ هويتك كمسلم"),
     (6.16, "وعدم المساومة على عقيدتك"), (8.0, "تحت ضغط المجاملة"), (9.72, "اعتز بدينك"),
     (10.96, "وخلّي «لا» اللي بتقولها"), (12.72, "نابعة من علم وثقة"), (14.64, "مش من تردد"), (16.0, "تابعونا لمزيد من هالمواضيع")],
}
# clip -> [(time, picture, options)]   mark: "!" "x"; emblem: scholar roundel; blur: text over blurred picture; cut: pixel wipe
SHOTS = {
 1: [(0, "two_men", {}), (3.36, "phone", {"mark": "!"}), (4.24, "decline", {}), (5.16, "tree", {}), (6.4, "book", {}), (11.0, "confident", {})],
 2: [(0, "tree", {"cut": 1}), (4.2, "tree", {"blur": 1}), (8.72, "mosque", {}), (11.16, "tree", {}), (14.08, "tree", {"star": 1}), (16.4, "tree", {"mark": "x"})],
 3: [(0, "book", {"cut": 1, "emblem": "ابن تيمية"}), (6.12, "eid", {}), (8.28, "mosque", {}), (11.68, "book", {"emblem": "ابن تيمية"}), (19.52, "decline", {"blur": 1})],
 4: [(0, "book", {"cut": 1, "emblem": "ابن باز"}), (6.96, "decline", {}), (11.28, "book", {"emblem": "ابن باز"}), (16.8, "tea", {"mark": "x"}), (18.72, "tea", {"blur": 1})],
 5: [(0, "phone", {"cut": 1}), (2.0, "book", {"emblem": "ابن القيّم"}), (10.88, "phone", {"mark": "x"}), (14.92, "phone", {"blur": 1}), (20.0, "book", {"emblem": "ابن القيّم"})],
 6: [(0, "town", {"cut": 1, "emblem": "محمد"}), (12.36, "eid", {}), (18.96, "confident", {})],
 7: [(0, "shake", {"cut": 1}), (3.24, "confident", {}), (8.0, "decline", {}), (9.72, "confident", {}), (16.0, "two_men", {"follow": 1})],
}

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p]))
STARTS, t = {}, 0.05
for c in range(1, 8):
    STARTS[c] = t; t += dur(f"audio/c{c}.mp3") + GAP
TOTAL = t + 1.1
texts = [(0 if (c, a) == (1, 0) else STARTS[c] + a, s) for c in TEXT for a, s in TEXT[c]]
shots = [(0 if (c, a) == (1, 0) else STARTS[c] + a, n, o) for c in SHOTS for a, n, o in SHOTS[c]]

y, x = np.mgrid[0:H, 0:W].astype(np.float32)
d = np.clip(np.hypot((x - W/2) / (W*.95), (y - H*.5) / (H*.62)), 0, 1)[..., None]
BG = Image.fromarray(((1-d)*np.array([22, 140, 222]) + d*np.array([6, 52, 122])).astype(np.uint8)).convert("RGBA")

def ease(k): k = max(0, min(1, k)); return 1 - (1-k)**3
def back(k): k = max(0, min(1, k)) - 1; return 1 + 2.4*k**3 + 1.4*k**2

_pic = {}
def pic(n):
    if n not in _pic:
        im = Image.open(f"img/{n}.png").convert("RGBA")
        if n == "two_men":   # generated on green: key it out
            a = np.array(im).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
            ex = g - np.maximum(r, b)
            a[..., 3] = 255 * np.clip(1 - (ex - 20) / 110, 0, 1); a[..., 1] = np.minimum(g, np.maximum(r, b) + 6)
            im = Image.fromarray(a.astype(np.uint8))
        im = im.crop(im.getchannel("A").point(lambda v: 255 * (v > 24)).getbbox())
        k = min(940 / im.width, 960 / im.height)
        _pic[n] = im.resize((int(im.width*k), int(im.height*k)), Image.LANCZOS)
    return _pic[n]

_txt = {}
def textimg(s, size, maxw=960):
    if (s, size) not in _txt:
        f = F(size); dr = ImageDraw.Draw(BG.copy()); lines = []
        ws = s.split(); L = lambda a: dr.textlength(" ".join(a), font=f, **RTL)
        if L(ws) <= maxw: lines = [s]
        else:   # two balanced lines, no orphan word
            c = min(range(1, len(ws)), key=lambda c: max(L(ws[:c]), L(ws[c:]))); lines = [" ".join(ws[:c]), " ".join(ws[c:])]
        assert all(L(l.split()) <= maxw + 40 for l in lines), s
        lh = int(size*1.5)
        im = Image.new("RGBA", (W, lh*len(lines) + 60)); sh = im.copy()
        for l, col, dy in ((sh, (0, 20, 60, 170), 7), (im, (255, 255, 255, 255), 0)):
            q = ImageDraw.Draw(l)
            for i, ln in enumerate(lines):
                q.text((W//2, 30 + lh*i + lh//2 + dy), ln, font=f, fill=col, anchor="mm", **RTL)
        sh = sh.filter(ImageFilter.GaussianBlur(8)); sh.alpha_composite(im); _txt[s, size] = sh
    return _txt[s, size]

def put(fr, im, cx, cy, scale=1, alpha=1):
    if scale != 1: im = im.resize((max(1, int(im.width*scale)), max(1, int(im.height*scale))), Image.BILINEAR)
    if alpha < 1: im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v*alpha)))
    x0, y0 = int(cx - im.width/2), int(cy - im.height/2)
    fr.paste(im, (x0, y0), im)

_mk = {}
def emblem(name):
    if name not in _mk:
        im = Image.new("RGBA", (480, 480)); q = ImageDraw.Draw(im)
        q.ellipse((50, 50, 430, 430), fill=(255, 255, 255, 190)); im = im.filter(ImageFilter.GaussianBlur(22)); q = ImageDraw.Draw(im)
        q.ellipse((75, 75, 405, 405), fill="white", outline=(16, 96, 176), width=6); q.ellipse((90, 90, 390, 390), outline=(16, 96, 176), width=2)
        sub = S if name == "محمد" else "رحمه الله"
        q.text((240, 215), name, font=F(96 if name == "محمد" else 72), fill=(10, 50, 110), anchor="mm", **RTL)
        q.text((240, 310), sub, font=F(30 if name == "محمد" else 38), fill=(10, 50, 110), anchor="mm", **RTL)
        _mk[name] = im
    return _mk[name]
def mark(m):
    if m not in _mk:
        im = Image.new("RGBA", (400, 400)); q = ImageDraw.Draw(im)
        if m == "x":
            q.ellipse((40, 40, 360, 360), fill=(222, 40, 48), outline="black", width=12)
            for a in ((130, 130, 270, 270), (270, 130, 130, 270)): q.line(a, fill="white", width=44)
        else:
            q.polygon([(150, 30), (250, 30), (222, 250), (178, 250)], fill=(255, 208, 30)); q.line([(150, 30), (250, 30), (222, 250), (178, 250), (150, 30)], fill="black", width=12, joint="curve")
            q.ellipse((160, 285, 240, 365), fill=(255, 208, 30), outline="black", width=12)
        _mk[m] = im.resize((230, 230), Image.LANCZOS)
    return _mk[m]

def frame(t):
    i = bisect.bisect_right([s[0] for s in shots], t) - 1; t0, n, o = shots[i]; u = t - t0
    end = shots[i+1][0] if i+1 < len(shots) else TOTAL
    same = i and shots[i-1][1] == n and not o.get("cut")
    fr = BG.copy(); p = pic(n)
    pop = 1 if same or i == 0 else .82 + .18*back(u/.32)
    al = 1 if same or i == 0 else ease(u/.18)
    zoom = 1 + .035*u/max(1, end-t0)
    em = o.get("emblem"); cy = 1290 if not em else 1390
    if em: zoom *= .8
    cy += 7*math.sin(t*1.9)
    if o.get("star"): zoom *= 1 + .5*ease(u/.7); cy += 330*ease(u/.7)
    put(fr, p, W/2, cy, pop*zoom, al)
    if o.get("blur"):
        k = ease(u/.35); s = fr.resize((270, 480)).filter(ImageFilter.GaussianBlur(1 + 7*k)).resize((W, H), Image.BILINEAR)
        fr = Image.blend(s, Image.new("RGBA", (W, H), (6, 50, 118, 255)), .32*k)
    if em:
        first = not (i and shots[i-1][2].get("emblem") == em)
        put(fr, emblem(em), W/2, 330 + 6*math.sin(t*1.6), back(u/.4) if first and u < .4 else 1)
    if o.get("mark") and u > .35:
        ex = o["mark"] == "x"
        put(fr, mark(o["mark"]), (910 if n == "phone" else 800) if ex else 850, 900 if ex else 860, max(.05, back((u-.35)/.3)))
    # text
    j = bisect.bisect_right([s[0] for s in texts], t) - 1; tt, s = texts[j]; v = t - tt
    k = 1 if j == 0 else ease(v/.16)
    if s == "#TITLE":
        put(fr, textimg("من تشبّه بقومٍ فهو منهم", 118), W/2, 420); put(fr, textimg("حكم الاحتفال بالكريسماس", 74), W/2, 610)
    else:
        size = 122 if len(s) <= 20 else 104
        y0 = 900 if o.get("blur") else (690 if em else 340 if o.get("follow") else 480)
        put(fr, textimg(s, size), W/2, y0 + 22*(1-k), .92 + .08*k, k)
    if o.get("follow"):
        z = back((u-.4)/.35) if u > .4 else 0
        if z > .05:
            b = Image.new("RGBA", (700, 260)); q = ImageDraw.Draw(b)
            q.rounded_rectangle((150, 10, 550, 140), 65, fill="white"); q.text((350, 72), "تابِعنا", font=F(70), fill=(10, 70, 150), anchor="mm", **RTL)
            q.text((350, 205), "@hadithdaily.bukhari", font=ImageFont.truetype("../seerah/assets/Baloo.ttf", 44), fill="white", anchor="mm")
            put(fr, b, W/2, 600, z*(1 + .03*math.sin(u*9)))
    # pixel wipe at section changes
    for st, _, oo in shots:
        if oo.get("cut") and abs(t - st) < .2:
            b = max(2, int(54*(1 - abs(t-st)/.2))); fr = fr.resize((max(1, W//b), max(1, H//b)), Image.BOX).resize((W, H), Image.NEAREST)
    fr = fr.convert("RGB")
    if TOTAL - t < .5: fr = Image.blend(Image.new("RGB", (W, H)), fr, max(0, (TOTAL-t)/.5))
    return fr

N = int(TOTAL*FPS)
def seg(a):
    k, lo, hi = a; out = f"/tmp/xm_seg{k:03d}.mp4"
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-threads", "1", "-preset", "veryfast", "-crf", "24", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(lo, hi): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0
    return out

if __name__ == "__main__":
    print("duration %.1f" % TOTAL)
    if "--check" in sys.argv:
        ts = [(texts[i][0] + min(texts[i+1][0] if i+1 < len(texts) else TOTAL-1, texts[i][0]+1.2))/2 + .2 for i in range(len(texts))]
        with Pool(4) as P: fs = P.map(frame, ts)
        for pg in range(0, len(fs), 24):
            sh = Image.new("RGB", (8*250, 3*444))
            for i, f in enumerate(fs[pg:pg+24]): sh.paste(f.resize((246, 438)), (i % 8*250, i//8*444))
            sh.save(sys.argv[2] + f"/check{pg//24}.jpg", quality=88)
        sys.exit()
    frame(0).save("cover.jpg", quality=92)
    n = 24; cuts = [N*i//n for i in range(n+1)]
    with Pool(4) as P: segs = P.map(seg, [(i, cuts[i], cuts[i+1]) for i in range(n)], chunksize=1)
    open("/tmp/xm_list.txt", "w").write("".join(f"file '{s}'\n" for s in segs))
    args, fl = [], []
    for c in STARTS:
        args += ["-i", f"audio/c{c}.mp3"]; ms = int(STARTS[c]*1000); fl.append(f"[{c}:a]aresample=48000,aformat=channel_layouts=mono,adelay={ms}[a{c}]")
    fl.append("".join(f"[a{c}]" for c in STARTS) + f"amix=inputs=7:normalize=0,loudnorm=I=-15:TP=-1.5,aresample=48000,apad,atrim=0:{N/FPS}[o]")
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", "/tmp/xm_list.txt", *args, "-filter_complex", ";".join(fl),
                           "-map", "0:v", "-map", "[o]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "reel.mp4"])
    for s in segs: os.remove(s)
