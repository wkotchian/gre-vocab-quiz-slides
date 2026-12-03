#!/usr/bin/env python3
"""GRE Quant Practice Udemy promo, v3: 35 s, licensed synthwave track, comic-book look that matches vincekotchian.com
(black + neon grid, Bangers lettering like the site's comic font, red/teal/yellow), cuts on the beat of the licensed track."""
import os, subprocess, math, wave, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1920, 1080, 30
BPM = 103.36; BEAT = 0.58050; BAR = BEAT * 4           # matched to the licensed track
TOTAL = 15 * BAR                                     # 34.8 s
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out3"); os.makedirs(OUT, exist_ok=True)
MUSIC_SRC, MUSIC_START = os.path.join(HERE, "music.mp3"), 8.057   # Synthwave Retro 80s by DELOSound (Pixabay Content License)
BANG = os.path.join(HERE, "fonts/package/files/bangers-latin-400-normal.woff")
INTER = "/home/claude/gre-vocab-quiz-slides/fonts/Inter-{}.otf"
BLACK, NAVY, TEAL, RED, YEL, WHITE, CYAN, GREEN = (10, 10, 10), (24, 59, 119), (14, 169, 169), (220, 53, 69), (255, 193, 7), (255, 255, 255), (60, 220, 255), (32, 190, 100)
ENC = ["-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS)]


def bang(s): return ImageFont.truetype(BANG, s)
def inter(w, s): return ImageFont.truetype(INTER.format(w), s)
def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3


# ---------- background: black with a neon perspective grid, like the site's hero ----------
def make_grid():
    im = Image.new("RGB", (W, H), BLACK); glow = Image.new("RGB", (W, H), (0, 0, 0)); g = ImageDraw.Draw(glow)
    hy = 380
    for i in range(-14, 15):                     # lines converging on the horizon
        g.line([(W // 2 + i * 40, hy), (W // 2 + i * 260, H)], fill=CYAN, width=3)
    y, step = hy, 14
    while y < H:
        g.line([(0, y), (W, y)], fill=CYAN, width=3); step *= 1.28; y += step
    for i in range(0, W, 120):                   # back wall
        g.line([(i, 0), (i, hy)], fill=(20, 90, 120), width=2)
    for j in range(0, hy, 120):
        g.line([(0, j), (W, j)], fill=(20, 90, 120), width=2)
    blur = glow.filter(ImageFilter.GaussianBlur(6))
    im = Image.blend(im, blur, 0.9); im.paste(Image.blend(im, glow, 0.55))
    return Image.blend(im, Image.new("RGB", (W, H), BLACK), 0.35)


GRID = make_grid()


def halftone(size, col, step=22):
    im = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for y in range(0, size[1], step):
        for x in range(0, size[0], step):
            r = 3 + 4 * (x / size[0]); d.ellipse([x - r, y - r, x + r, y + r], fill=col + (60,))
    return im


def burst(d, cx, cy, r1, r2, n, fill, outline=BLACK, rot=0):
    pts = []
    for i in range(n * 2):
        a = rot + i * math.pi / n; r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=fill, outline=outline, width=8)


def outlined(d, xy, text, f, fill, stroke=BLACK, sw=8, anchor="mm"):
    d.text(xy, text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def slam_paste(base, layer, t, t0, cx, cy):
    """layer (RGBA) slams in at t0: scale 1.6 -> 1.0 over 0.18 s, with a small shake after."""
    if t < t0: return
    k = ease((t - t0) / 0.18); s = 1.6 - 0.6 * k
    lw, lh = int(layer.width * s), int(layer.height * s)
    lay = layer.resize((lw, lh), Image.LANCZOS)
    sh = 0
    if 0.18 < t - t0 < 0.45: sh = int(10 * math.sin((t - t0) * 90) * (0.45 - (t - t0)) / 0.27)
    base.paste(lay, (cx - lw // 2 + sh, cy - lh // 2 - sh // 2), lay)


def caption(text, f, fill=WHITE, box=YEL, tcol=BLACK, pad=(40, 24)):
    tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    bb = tmp.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + pad[0] * 2, bb[3] - bb[1] + pad[1] * 2
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([12, 12, w + 12, h + 12], fill=BLACK)
    d.rectangle([0, 0, w, h], fill=box, outline=BLACK, width=6)
    d.text((pad[0] - bb[0], pad[1] - bb[1]), text, font=f, fill=tcol)
    return im


def word_layer(text, size, fill, sw=10, rot=0):
    f = bang(size); tmp = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    bb = tmp.textbbox((0, 0), text, font=f, stroke_width=sw)
    im = Image.new("RGBA", (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((20 - bb[0], 20 - bb[1]), text, font=f, fill=fill, stroke_width=sw, stroke_fill=BLACK)
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im


KNIGHT = Image.open("/home/claude/udemy-quant/c45.jpg").convert("RGB")


def knight_panel(w):
    k = KNIGHT.resize((w, int(w * KNIGHT.height / KNIGHT.width)), Image.LANCZOS)
    p = Image.new("RGBA", (k.width + 36, k.height + 36), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rectangle([18, 18, k.width + 30, k.height + 30], fill=BLACK)
    p.paste(k, (6, 6)); d.rectangle([6, 6, k.width + 6, k.height + 6], outline=BLACK, width=8)
    return p


# ---------- scenes (times in seconds, on the beat grid) ----------
S = [0, 2 * BAR, 4 * BAR, 7 * BAR, 9 * BAR, 11 * BAR, 13 * BAR, 15 * BAR]
TITLE_L = word_layer("GRE QUANT PRACTICE!", 170, YEL, rot=-4)
SUB_L = caption("697 questions by Vince Kotchian", inter("Black", 54))
KN = knight_panel(620)
KS = knight_panel(440)


def sc_title(t, im, d):
    burst(d, W // 2, 500, 640 * ease(t / 0.25), 470 * ease(t / 0.25), 16, RED, rot=t * 0.15)
    slam_paste(im, TITLE_L, t, 0.15, W // 2, 440)
    if t > BEAT * 2: im.paste(SUB_L, (W // 2 - SUB_L.width // 2, 640), SUB_L)
    if t > BEAT * 4:
        k = ease((t - BEAT * 4) / 0.3); im.paste(KS, (int(W - KS.width - 40 + (1 - k) * 700), H - KS.height - 30), KS)


SNEAK1 = caption("GRE math questions are sneaky.", bang(110), box=WHITE)
SNEAK2 = word_layer("SO WE WROTE 697 SNEAKY ONES.", 120, YEL, rot=3)


def sc_sneaky(t, im, d):
    k = ease(t / 0.25); im.paste(SNEAK1, (int(-SNEAK1.width + k * (W // 2 + SNEAK1.width // 2)), 280), SNEAK1)
    slam_paste(im, SNEAK2, t, BAR, W // 2, 680)


Q = ("A dog owns 25% as many shares of a biscuit company as a cat does, and the cat owns 40% of the company's shares. "
     "A parrot owns all the other shares. The parrot owns what percent more shares than the cat?")
CH = ["10%", "20%", "25%", "50%", "125%"]


def wrap(d, text, f, width):
    out, cur = [], ""
    for w in text.split():
        s = (cur + " " + w).strip()
        if d.textlength(s, font=f) <= width: cur = s
        else: out.append(cur); cur = w
    out.append(cur); return out


WRONG_L = word_layer("SNEAKY, RIGHT?", 150, YEL, rot=-6)
RIGHT_L = word_layer("BOOM! C, 25%", 150, GREEN, rot=-4)


def sc_question(t, im, d):
    # comic panel
    d.rectangle([90, 70, W - 90, 1010], fill=WHITE, outline=BLACK, width=10)
    d.rectangle([90, 70, W - 90, 150], fill=NAVY)
    d.text((130, 110), "PRACTICE TEST 3: ARITHMETIC", font=bang(60), fill=YEL, anchor="lm")
    secs = max(0, 104 - int(t * 6)) if t < 1 * BAR else 92
    d.text((W - 130, 110), f"{secs // 60}:{secs % 60:02d}", font=bang(64), fill=WHITE, anchor="rm")
    f = inter("SemiBold", 44); y = 200
    for ln in wrap(d, Q, f, 980):
        d.text((140, y), ln, font=f, fill=BLACK); y += 60
    for i, c in enumerate(CH):
        yy = 200 + i * 108; fill = (230, 236, 245)
        if t > 1 * BAR and t < 2 * BAR and i == 0: fill = RED
        if t >= 2 * BAR and i == 2: fill = GREEN
        d.rectangle([1190, yy, 1780, yy + 88], fill=fill, outline=BLACK, width=5)
        d.text((1230, yy + 44), "ABCDE"[i], font=bang(60), fill=NAVY if fill[0] > 200 and fill != RED else WHITE, anchor="lm")
        d.text((1310, yy + 44), c, font=inter("Bold", 46), fill=BLACK if fill == (230, 236, 245) else WHITE, anchor="lm")
    if 1 * BAR < t < 2 * BAR:
        slam_paste(im, WRONG_L, t, 1 * BAR, 600, 760)
        note = caption("The trap: subtracting the percents. It asks for percent MORE.", inter("Bold", 40), box=YEL)
        if t > 1 * BAR + 2 * BEAT: im.paste(note, (W // 2 - note.width // 2, 880), note)
    if t >= 2 * BAR:
        slam_paste(im, RIGHT_L, t, 2 * BAR, 620, 780)
        note = caption("Dog 10%. Parrot 50%. 50 is 25% more than 40.", inter("Bold", 40), box=WHITE)
        if t > 2 * BAR + 2 * BEAT: im.paste(note, (W // 2 - note.width // 2, 900), note)


NOTE_HEAD = word_layer("EVERY WRONG ANSWER GETS A NOTE", 120, WHITE)
NOTES = [("B  15/56", "Counted only red first, then blue. Blue first also works."),
         ("A  3 hours", "Treated 20 minutes as 0.2 hour."),
         ("B  11N/60", "Took 2/3 of all N albums as rock, not 2/3 of the rest.")]


def sc_notes(t, im, d):
    im.paste(NOTE_HEAD, (W // 2 - NOTE_HEAD.width // 2, 90), NOTE_HEAD)
    for i, (a, n) in enumerate(NOTES):
        t0 = BEAT * 1 + i * BEAT * 2
        if t < t0: continue
        k = ease((t - t0) / 0.2); y = 330 + i * 220
        x = int(140 + (1 - k) * (W if i % 2 == 0 else -W))
        d.rectangle([x + 14, y + 14, x + 1654, y + 184], fill=BLACK)
        d.rectangle([x, y, x + 1640, y + 170], fill=WHITE, outline=BLACK, width=6)
        d.text((x + 40, y + 52), a, font=bang(70), fill=RED, anchor="lm")
        d.text((x + 40, y + 122), n, font=inter("Bold", 40), fill=BLACK, anchor="lm")


STATS = [("6", "TIMED TESTS", TEAL), ("697", "QUESTIONS", RED), ("100%", "EXPLAINED", YEL)]


def sc_stats(t, im, d):
    for i, (n, label, col) in enumerate(STATS):
        t0 = i * BEAT * 2
        if t < t0: continue
        cx = 340 + i * 620
        k = ease((t - t0) / 0.18)
        burst(d, cx, 470, 300 * k, 230 * k, 12, col, rot=i)
        outlined(d, (cx, 450), n, bang(int(210 * k) + 1), WHITE, sw=10)
        outlined(d, (cx, 800), label, bang(90), WHITE, sw=8)


VINCE_L = word_layer("BY VINCE KOTCHIAN", 150, YEL, rot=-3)
MK_L = word_layer("CREATOR OF GRE MATH KNIGHT", 96, WHITE, sw=8)
V1 = caption("Full-time GRE tutor since 2007", inter("Black", 48), box=WHITE)
V2 = caption("Author of Barron's 6 GRE Practice Tests", inter("Black", 48), box=WHITE)


def sc_vince(t, im, d):
    slam_paste(im, VINCE_L, t, 0, 640, 200)
    if t > BEAT * 1:
        k = ease((t - BEAT) / 0.25); im.paste(KN, (int(W - KN.width - 60 + (1 - k) * 800), 110), KN)
    if t > BEAT * 2: slam_paste(im, MK_L, t, BEAT * 2, 640, 420)
    if t > BEAT * 4: im.paste(V1, (100, 620), V1)
    if t > BEAT * 5: im.paste(V2, (100, 780), V2)


END1 = word_layer("ENROLL NOW!", 200, YEL, rot=-4)
END2 = caption("GRE Quant Practice: 697 Questions by Vince Kotchian", inter("Black", 50))


def sc_end(t, im, d):
    burst(d, 700, 380, 560, 420, 16, RED, rot=t * 0.2)
    slam_paste(im, END1, t, 0, 700, 380)
    im.paste(KN, (W - KN.width - 60, 330), KN)
    if t > BEAT * 2: im.paste(END2, (W // 2 - END2.width // 2, 800), END2)


SCENES = [sc_title, sc_sneaky, sc_question, sc_notes, sc_stats, sc_vince, sc_end]


def frame(t):
    i = max(j for j in range(len(SCENES)) if S[j] <= t)
    im = GRID.copy(); d = ImageDraw.Draw(im)
    SCENES[i](t - S[i], im, d)
    # quick white flash on every cut, comic-style
    dt = t - S[i]
    if i > 0 and dt < 0.07: im = Image.blend(im, Image.new("RGB", (W, H), WHITE), 0.6)
    if t > TOTAL - 0.6: im = Image.blend(im, Image.new("RGB", (W, H), BLACK), (t - (TOTAL - 0.6)) / 0.6)
    return im


# ---------- chiptune, 150 BPM, A minor -> C, 20 bars ----------
SR = 48000


def note_hz(m): return 440 * 2 ** ((m - 69) / 12)


def sq(f, n, duty=0.5):
    ph = (np.arange(n) * f / SR) % 1; return np.where(ph < duty, 1.0, -1.0)


def tri(f, n):
    ph = (np.arange(n) * f / SR) % 1; return 4 * np.abs(ph - 0.5) - 1


def music(path):
    n = int(SR * TOTAL); mix = np.zeros(n)
    def add(sig, t0, gain):
        a = int(t0 * SR); b = min(n, a + len(sig)); mix[a:b] += gain * sig[:b - a]
    def env(nn, a=0.005, rel=0.06):
        e = np.ones(nn); na = int(a * SR); nr = int(rel * SR)
        e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]  # Am F C G
    s8 = BEAT / 2; s16 = BEAT / 4
    # lead hook (16ths/8ths), one bar per chord; (step_in_16ths, midi, length_in_16ths)
    hook = [[(0, 76, 2), (2, 76, 1), (3, 79, 1), (4, 81, 2), (6, 79, 2), (8, 76, 2), (10, 72, 2), (12, 74, 4)],
            [(0, 72, 2), (2, 72, 1), (3, 74, 1), (4, 77, 2), (6, 76, 2), (8, 72, 2), (10, 69, 2), (12, 72, 4)],
            [(0, 79, 2), (2, 79, 1), (3, 81, 1), (4, 84, 2), (6, 83, 2), (8, 79, 2), (10, 76, 2), (12, 79, 4)],
            [(0, 83, 2), (2, 81, 2), (4, 79, 2), (6, 77, 2), (8, 79, 4), (12, 74, 2), (14, 76, 2)]]
    for bar in range(20):
        t0 = bar * BAR; root, ch = prog[bar % 4]; intro = bar < 2; outro = bar >= 19
        # drums
        for b in range(4):
            tb = t0 + b * BEAT
            if not intro or b in (0, 2):
                kl = int(0.18 * SR); tt = np.arange(kl) / SR
                kick = np.sin(2 * np.pi * (50 + 110 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
                if b in (0, 2): add(kick, tb, 0.9)
            if b in (1, 3) and not intro:
                sl = int(0.16 * SR); tt = np.arange(sl) / SR
                snare = (np.random.uniform(-1, 1, sl) * 0.8 + 0.4 * np.sin(2 * np.pi * 190 * tt)) * np.exp(-tt * 22)
                add(snare, tb, 0.5)
            for h in range(2):
                hl = int(0.04 * SR); hat = np.random.uniform(-1, 1, hl) * np.exp(-np.arange(hl) / SR * 90)
                add(hat, tb + h * s8, 0.16 if h else 0.1)
        # bass: octave-bouncing 8ths
        for k in range(8):
            m = root - 12 + (12 if k % 2 else 0); nn = int(s8 * 0.9 * SR)
            add(tri(note_hz(m), nn) * env(nn), t0 + k * s8, 0.42)
        # arpeggio stabs (square, 25% duty) on 16ths, quieter
        for k in range(16):
            m = ch[k % 3] + 12; nn = int(s16 * 0.8 * SR)
            add(sq(note_hz(m), nn, 0.25) * env(nn, rel=0.02), t0 + k * s16, 0.06 if not intro else 0.09)
        # lead from bar 2, octave-up variation on the second pass, rests in the end bar
        if 2 <= bar < 19:
            for st, m, ln in hook[bar % 4]:
                mm = m + (12 if 10 <= bar < 14 else 0) - (0 if bar < 10 else 0)
                nn = int(ln * s16 * 0.92 * SR)
                vib = 1 + 0.004 * np.sin(2 * np.pi * 6 * np.arange(nn) / SR)
                ph = np.cumsum(note_hz(mm) * vib / SR) % 1
                lead = np.where(ph < 0.5, 1.0, -1.0) * env(nn, rel=0.03)
                add(lead, t0 + st * s16, 0.13)
        if outro:  # final hit
            add(sq(note_hz(69), int(0.9 * SR), 0.5) * np.exp(-np.arange(int(0.9 * SR)) / SR * 3), t0, 0.15)
    # gentle lowpass to tame the squares, then normalize
    k = np.ones(6) / 6; mix = np.convolve(mix, k, mode="same")
    mix = np.tanh(mix * 1.2); mix = mix / np.max(np.abs(mix)) * 0.85
    st = np.stack([mix, np.roll(mix, 200)], axis=1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    import sys
    if "--frames" in sys.argv:
        for name, t in [("t1", 3.0), ("t2", S[1] + 3.0), ("t3a", S[2] + BAR + 1.5), ("t3b", S[2] + 2 * BAR + 1.5), ("t4", S[3] + 4.0),
                        ("t5", S[4] + 4.0), ("t6", S[5] + 4.0), ("t7", S[6] + 3.0)]:
            frame(t).save(os.path.join(OUT, name + ".jpg"), quality=90)
        sys.exit()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(MUSIC_START), "-t", str(TOTAL), "-i", MUSIC_SRC,
                    "-af", f"afade=t=in:st=0:d=0.05,afade=t=out:st={TOTAL - 1.6}:d=1.6", "-ar", "48000", "-ac", "2",
                    os.path.join(OUT, "music.wav")], check=True)
    tmp = os.path.join(OUT, "video.tmp.mp4")
    pr = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-"] + ENC + [tmp], stdin=subprocess.PIPE)
    for i in range(int(TOTAL * FPS)):
        pr.stdin.write(frame(i / FPS).tobytes())
    pr.stdin.close(); assert pr.wait() == 0
    os.replace(tmp, os.path.join(OUT, "video.mp4"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(OUT, "video.mp4"), "-i", os.path.join(OUT, "music.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-ac", "2", "-shortest",
                    os.path.join(HERE, "gre-quant-promo-v3.mp4")], check=True)
    print("done", TOTAL)
