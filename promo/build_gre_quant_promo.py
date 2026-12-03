#!/usr/bin/env python3
"""Udemy promo video for GRE Quant Practice: 697 Questions by Vince Kotchian (1920x1080, 30 fps, ~70 s).
Scenes are PIL stills (some with simple per-frame animation), encoded one file per scene, joined, music added."""
import os, subprocess, math, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out"); os.makedirs(OUT, exist_ok=True)
F = "/home/claude/gre-vocab-quiz-slides/fonts/Inter-{}.otf"
NAVY, NAVY2, BLUE, GOLD, WHITE, GREEN, RED, GREY = (0, 30, 92), (16, 52, 128), (0, 87, 222), (255, 196, 30), (255, 255, 255), (32, 170, 90), (214, 40, 40), (170, 185, 215)
ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]


def font(w, s):
    return ImageFont.truetype(F.format(w), s)


def base():
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 14, W, H], fill=GOLD)
    return im, d


def ctext(d, y, t, f, fill=WHITE):
    d.text((W // 2, y), t, font=f, fill=fill, anchor="mm")


def wrap(d, text, f, width):
    out, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width: cur = t
        else: out.append(cur); cur = w
    out.append(cur); return out


def encode_still(img, dur, name, fade_in=0.4, fade_out=0.4):
    p = os.path.join(OUT, name + ".jpg"); img.save(p, quality=95)
    vf = f"format=yuv420p,loop=-1:1,trim=duration={dur}"
    if fade_in: vf += f",fade=t=in:st=0:d={fade_in}"
    if fade_out: vf += f",fade=t=out:st={dur - fade_out}:d={fade_out}"
    tmp = os.path.join(OUT, name + ".tmp.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", p, "-vf", vf] + ENC + [tmp], check=True)
    os.replace(tmp, os.path.join(OUT, name + ".mp4"))


def encode_frames(frame_fn, dur, name):
    n = int(round(dur * FPS))
    tmp = os.path.join(OUT, name + ".tmp.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-"] + ENC + [tmp], stdin=subprocess.PIPE)
    for i in range(n):
        pr.stdin.write(frame_fn(i / FPS).tobytes())
    pr.stdin.close(); assert pr.wait() == 0
    os.replace(tmp, os.path.join(OUT, name + ".mp4"))


def fade(img, t, dur, fi=0.4, fo=0.4):
    a = min(1, t / fi if fi else 1, (dur - t) / fo if fo else 1)
    a = max(0, a)
    if a >= 1: return img
    return Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), img, a)


# ---------- scenes ----------
def s1_title():
    im, d = base()
    knight = Image.open("/home/claude/udemy-quant/c45.jpg").convert("RGB")
    bg = knight.resize((W, int(W * knight.height / knight.width))).filter(ImageFilter.GaussianBlur(24))
    bg = Image.blend(bg.crop((0, (bg.height - H) // 2, W, (bg.height - H) // 2 + H)), Image.new("RGB", (W, H), NAVY), 0.55)
    im.paste(bg, (0, 0)); d = ImageDraw.Draw(im)
    k = knight.resize((900, int(900 * knight.height / knight.width)))
    im.paste(k, ((W - k.width) // 2, 110))
    ctext(d, 760, "GRE Quant Practice", font("Black", 104))
    ctext(d, 860, "697 questions by Vince Kotchian", font("Bold", 56), GOLD)
    d.rectangle([0, H - 14, W, H], fill=GOLD)
    return im


def s2_what():
    im, d = base()
    ctext(d, 150, "Timed practice tests in the real GRE format", font("Black", 66))
    rows = [("Full-length Quant section 1", "27"), ("Full-length Quant section 2", "27"), ("Arithmetic", "131"),
            ("Algebra, Part 1", "145"), ("Algebra, Part 2", "145"), ("Geometry and Data Analysis", "222")]
    y = 270
    for name, n in rows:
        d.rounded_rectangle([360, y, W - 360, y + 92], radius=20, fill=NAVY2)
        d.text((410, y + 46), name, font=font("SemiBold", 44), fill=WHITE, anchor="lm")
        d.text((W - 410, y + 46), f"{n} questions", font=font("Bold", 44), fill=GOLD, anchor="rm"); y += 112
    ctext(d, 990, "Multiple choice, select all that apply, and Quantitative Comparison", font("SemiBold", 38), GREY)
    return im


Q = ("A dog owns 25% as many shares of a biscuit company as a cat does, and the cat owns 40% of the company's shares. "
     "A parrot owns all the other shares. The parrot owns what percent more shares than the cat?")
CH = ["10%", "20%", "25%", "50%", "125%"]


def question_frame(state, timer=None):
    im, d = base()
    d.text((120, 80), "Practice Test 3: Arithmetic", font=font("Bold", 40), fill=GOLD)
    if timer is not None:
        d.rounded_rectangle([W - 400, 60, W - 120, 130], radius=16, fill=NAVY2)
        d.text((W - 260, 95), timer, font=font("Bold", 44), fill=WHITE, anchor="mm")
    f = font("SemiBold", 48); y = 190
    for ln in wrap(d, Q, f, 1000):
        d.text((120, y), ln, font=f, fill=WHITE); y += 66
    for i, c in enumerate(CH):
        yy = 190 + i * 118
        fill, border = NAVY2, None
        if state.get("pick") == i: fill = RED
        if state.get("correct") == i: fill = GREEN
        d.rounded_rectangle([1200, yy, 1800, yy + 96], radius=20, fill=fill)
        d.text((1250, yy + 48), "ABCDE"[i], font=font("Black", 46), fill=GOLD if fill == NAVY2 else WHITE, anchor="lm")
        d.text((1330, yy + 48), c, font=font("SemiBold", 46), fill=WHITE, anchor="lm")
    if state.get("note"):
        title, body, col = state["note"]
        d.rounded_rectangle([120, 760, 1800, 1010], radius=24, fill=(255, 255, 255))
        d.text((170, 800), title, font=font("Black", 44), fill=col)
        fy = 870
        for ln in wrap(d, body, font("SemiBold", 40), 1560):
            d.text((170, fy), ln, font=font("SemiBold", 40), fill=NAVY); fy += 56
    return im


def s3_question(t):
    dur = 18.0
    if t < 6:
        secs = 105 - int(t * 2.5)
        img = question_frame({}, f"{secs // 60}:{secs % 60:02d} left")
    elif t < 11:
        img = question_frame({"pick": 0, "note": ("You picked A: 10%",
                              "Subtracted 40% from 50% and gave the gap in percentage points. The question asks for percent more.", RED)}, "1:30 left")
    else:
        img = question_frame({"correct": 2, "note": ("Correct answer: C, 25%",
                              "Dog: 25% of 40% = 10%. Parrot: 100% - 40% - 10% = 50%. 50 is 10 more than 40, and 10 is 25% of 40.", GREEN)}, "1:30 left")
    return fade(img, t, dur)


def s4_notes():
    im, d = base()
    ctext(d, 170, "Every wrong answer has a note", font("Black", 76))
    ctext(d, 260, "that names the mistake behind it", font("Bold", 56), GOLD)
    notes = [("B  15/56", "Counted only red first, then blue. Blue first also works."),
             ("A  3 hours", "Treated 20 minutes as 0.2 hour, so 15 periods became 3 hours."),
             ("B  11N/60", "Took 2/3 of all N albums as rock, not 2/3 of the rest.")]
    y = 370
    for a, n in notes:
        d.rounded_rectangle([260, y, W - 260, y + 160], radius=24, fill=WHITE)
        d.text((310, y + 50), a, font=font("Black", 46), fill=RED, anchor="lm")
        d.text((310, y + 112), n, font=font("SemiBold", 40), fill=NAVY, anchor="lm"); y += 190
    ctext(d, 980, "So you fix the habit, not just the question", font("SemiBold", 44), GREY)
    return im


def s5_vince():
    im, d = base()
    ctext(d, 200, "By Vince Kotchian", font("Black", 80))
    items = ["Full-time GRE tutor since 2007", "Author of Barron's 6 GRE Practice Tests",
             "Creator of the GRE Math Knight app", "Every question written for this course"]
    y = 360
    for s in items:
        d.ellipse([480, y + 14, 512, y + 46], fill=GOLD)
        d.text((550, y + 30), s, font=font("SemiBold", 56), fill=WHITE, anchor="lm"); y += 130
    return im


def s6_who():
    im, d = base()
    ctext(d, 330, "For the stage after you've learned the concepts", font("Black", 66))
    ctext(d, 470, "Build speed and accuracy under time pressure,", font("SemiBold", 54), GOLD)
    ctext(d, 550, "and learn which traps catch you.", font("SemiBold", 54), GOLD)
    ctext(d, 720, "Retake any test as often as you like.", font("SemiBold", 50), WHITE)
    return im


def s7_cta():
    im = s1_title(); d = ImageDraw.Draw(im)
    d.rectangle([0, 700, W, 1066], fill=NAVY)
    ctext(d, 790, "GRE Quant Practice: 697 Questions", font("Black", 84))
    ctext(d, 890, "Enroll and start Practice Test 1 today", font("Bold", 56), GOLD)
    ctext(d, 980, "by Vince Kotchian", font("SemiBold", 44), WHITE)
    return im


def music(path, dur):
    sr = 48000; t = np.arange(int(sr * dur)) / sr
    bpm = 92; beat = 60 / bpm; bar = beat * 4
    chords = [[60, 64, 67, 72], [55, 59, 62, 67], [57, 60, 64, 69], [53, 57, 60, 65]]  # C G Am F
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    out = np.zeros_like(t)
    nbars = int(dur / bar) + 1
    for b in range(nbars):
        ch = chords[b % 4]; s0 = b * bar
        seg = (t >= s0) & (t < s0 + bar)
        tt = t[seg] - s0
        env = np.minimum(1, tt / 0.6) * np.minimum(1, (bar - tt) / 0.6)
        pad = sum(np.sin(2 * np.pi * hz(m) * tt) + 0.3 * np.sin(2 * np.pi * hz(m) * 2 * tt) for m in ch) / 6
        out[seg] += 0.22 * pad * env
        bass = np.sin(2 * np.pi * hz(ch[0] - 24) * tt) * np.minimum(1, tt / 0.05)
        out[seg] += 0.18 * bass * np.exp(-tt * 0.8)
        for k in range(8):  # eighth-note plucks over the chord
            p0 = k * beat / 2
            ps = (tt >= p0) & (tt < p0 + beat / 2)
            pt = tt[ps] - p0
            m = ch[[0, 2, 1, 3, 2, 1, 3, 2][k]] + 12
            out[np.where(seg)[0][ps]] += 0.07 * np.sin(2 * np.pi * hz(m) * pt) * np.exp(-pt * 9)
    fade_len = int(sr * 2.5)
    out[-fade_len:] *= np.linspace(1, 0, fade_len); out[:int(sr * 0.8)] *= np.linspace(0, 1, int(sr * 0.8))
    out = out / np.max(np.abs(out)) * 0.6
    st = np.stack([out, np.roll(out, 240)], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    import sys
    if "--frames" in sys.argv:
        s1_title().save(os.path.join(OUT, "f1.jpg")); s2_what().save(os.path.join(OUT, "f2.jpg"))
        s3_question(8).save(os.path.join(OUT, "f3a.jpg")); s3_question(14).save(os.path.join(OUT, "f3b.jpg"))
        s4_notes().save(os.path.join(OUT, "f4.jpg")); s5_vince().save(os.path.join(OUT, "f5.jpg"))
        s6_who().save(os.path.join(OUT, "f6.jpg")); s7_cta().save(os.path.join(OUT, "f7.jpg"))
        sys.exit()
    scenes = [("a1", lambda: encode_still(s1_title(), 5.0, "a1", fade_in=0.8)),
              ("a2", lambda: encode_still(s2_what(), 9.0, "a2")),
              ("a3", lambda: encode_frames(s3_question, 18.0, "a3")),
              ("a4", lambda: encode_still(s4_notes(), 10.0, "a4")),
              ("a5", lambda: encode_still(s5_vince(), 9.0, "a5")),
              ("a6", lambda: encode_still(s6_who(), 8.0, "a6")),
              ("a7", lambda: encode_still(s7_cta(), 8.0, "a7", fade_out=1.2))]
    for n, fn in scenes: fn()
    with open(os.path.join(OUT, "list.txt"), "w") as f:
        for n, _ in scenes: f.write(f"file '{n}.mp4'\n")
    total = 5 + 9 + 18 + 10 + 9 + 8 + 8
    music(os.path.join(OUT, "music.wav"), total)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", os.path.join(OUT, "list.txt"),
                    "-c", "copy", os.path.join(OUT, "video.mp4")], check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, "video.mp4"), "-i", os.path.join(OUT, "music.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-shortest",
                    os.path.join(HERE, "gre-quant-promo.mp4")], check=True)
    print("done", total, "s")
