#!/usr/bin/env python3
"""GRE Quant Instagram carousels from the Udemy course questions (pilot, Dec 2026).

Builds quant_queue.json and two 1080x1350 slides per item in quant/:
  slide 1: the question and five answer choices
  slide 2: the answer, the explanation, the trap answer and why it's wrong, and the course line

Usage: python3 make_quant_carousel.py <payload.json> [N] [START]   (renders N items numbered from START; earlier items are kept)
Questions are text-only multiple choice with 5 short choices, rotated by section.
"""
import json, os, re, sys, html as H
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "quant")
W, Hh = 1080, 1350
NAVY, BLUE, GOLD, WHITE, GREEN, RED = (0, 30, 92), (0, 87, 222), (255, 196, 30), (255, 255, 255), (32, 170, 90), (214, 40, 40)
FONTS = os.path.join(HERE, "fonts")


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, f"Inter-{name}.otf"), size)


def plain(s):
    s = re.sub(r"</p>\s*<p>", "\n", s)
    return H.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def wrap(d, text, f, width):
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            t = (cur + " " + w).strip()
            if d.textlength(t, font=f) <= width:
                cur = t
            else:
                lines.append(cur); cur = w
        lines.append(cur)
    return lines


def pick(payload):
    by = {}
    for t in payload.values():
        for q in t["questions"]:
            p = q["prompt"]
            allh = p["question"] + "".join(p["answers"]) + p["explanation"]
            if q["assessment_type"] != "multiple-choice" or len(p["answers"]) != 5:
                continue
            if re.search(r"<(img|table|sup|sub|svg|br|ul|ol|li|span|strong|em)\b", allh):
                continue
            qp, ex = plain(p["question"]), plain(p["explanation"])
            if len(qp) > 230 or len(ex) > 260 or max(len(plain(a)) for a in p["answers"]) > 28:
                continue
            by.setdefault(q.get("section") or "Quant", []).append(q)
    order = ["Arithmetic", "Algebra", "Geometry", "Data Analysis"]
    items, i = [], 0
    while any(by.get(s) for s in order):
        s = order[i % len(order)]; i += 1
        if by.get(s):
            items.append(by[s].pop(0))
    return items


def header(d, label):
    d.rectangle([0, 0, W, 150], fill=BLUE)
    d.text((70, 48), label, font=font("Black", 52), fill=WHITE)
    d.text((W - 70, 58), "@gre_vocab_cartoons", font=font("SemiBold", 32), fill=GOLD, anchor="ra")


def slide1(item, path):
    im = Image.new("RGB", (W, Hh), NAVY); d = ImageDraw.Draw(im)
    header(d, f"GRE QUANT #{item['num']}")
    y = 210
    f = font("SemiBold", 46)
    for ln in wrap(d, item["question"], f, W - 140):
        d.text((70, y), ln, font=f, fill=WHITE); y += 64
    y += 30
    fa = font("SemiBold", 42)
    for L, a in zip("ABCDE", item["answers"]):
        d.rounded_rectangle([70, y, W - 70, y + 88], radius=20, fill=(16, 52, 128))
        d.text((110, y + 44), L, font=font("Black", 44), fill=GOLD, anchor="lm")
        d.text((180, y + 44), a, font=fa, fill=WHITE, anchor="lm"); y += 104
    d.text((W // 2, Hh - 80), "Swipe for the answer and the trap", font=font("Bold", 40), fill=GOLD, anchor="mm")
    im.save(path, quality=92)
    return y


def slide2(item, path):
    im = Image.new("RGB", (W, Hh), NAVY); d = ImageDraw.Draw(im)
    header(d, f"GRE QUANT #{item['num']}")
    y = 210
    d.text((70, y), f"Answer: {item['answer']}  {item['answers']['ABCDE'.index(item['answer'])]}", font=font("Black", 58), fill=GREEN); y += 100
    f = font("Regular", 42)
    for ln in wrap(d, item["explanation"], f, W - 140):
        d.text((70, y), ln, font=f, fill=WHITE); y += 58
    y += 40
    d.text((70, y), f"Trap: {item['trap']}  {item['answers']['ABCDE'.index(item['trap'])]}", font=font("Black", 48), fill=RED); y += 78
    for ln in wrap(d, item["trap_why"], f, W - 140):
        d.text((70, y), ln, font=f, fill=WHITE); y += 58
    d.rectangle([0, Hh - 230, W, Hh], fill=BLUE)
    d.text((W // 2, Hh - 150), "24 full GRE Quant tests in my Udemy courses.", font=font("Bold", 42), fill=WHITE, anchor="mm")
    d.text((W // 2, Hh - 95), "Search Vince Kotchian on Udemy.", font=font("Bold", 42), fill=WHITE, anchor="mm")
    im.save(path, quality=92)
    return y


def build(payload_path, n, start=1):
    """Renders n items numbered from `start`. Items already in quant_queue.json with a lower number
    (already posted) are kept; only rendered items are written, so the full question bank never
    goes into this public repo."""
    os.makedirs(OUT, exist_ok=True)
    items = pick(json.load(open(payload_path)))[:n]
    old = json.load(open(os.path.join(HERE, "quant_queue.json"))) if os.path.exists(os.path.join(HERE, "quant_queue.json")) else []
    queue = [q for q in old if q["num"] < start]
    for k, q in enumerate(items, start):
        p = q["prompt"]; ans = [plain(a) for a in p["answers"]]
        ci = "abcde".index(q["correct_response"][0])
        # trap = the wrong answer whose note names the most tempting mistake: first wrong answer with a note
        wrong = [i for i in range(5) if i != ci and p["feedbacks"][i]]
        ti = wrong[0]
        item = {"num": k, "section": q.get("section"), "question": plain(p["question"]), "answers": ans,
                "answer": "ABCDE"[ci], "explanation": plain(p["explanation"]), "trap": "ABCDE"[ti],
                "trap_why": p["feedbacks"][ti].strip(),
                "slides": [f"quant/q{k}-1.jpg", f"quant/q{k}-2.jpg"],
                "caption": (f"GRE Quant #{k}: {(q.get('section') or 'quant').lower()}. Try it, then swipe for the answer "
                            "and the trap answer people pick.\n\nFor more questions like this, my GRE Quant Practice Tests courses on Udemy have 24 full-length tests, "
                            "27 questions in 47 minutes each, and every answer choice has an explanation. The link is in my bio.\n\n"
                            "#GRE #GREquant #GREmath #GREprep")}
        queue.append(item)
        if True:
            y1 = slide1(item, os.path.join(HERE, item["slides"][0]))
            y2 = slide2(item, os.path.join(HERE, item["slides"][1]))
            assert y1 < Hh - 120 and y2 < Hh - 240, f"item {k} overflows ({y1}, {y2})"
    json.dump(queue, open(os.path.join(HERE, "quant_queue.json"), "w"), indent=1, ensure_ascii=False)
    print(len(queue), "items in queue;", len(items), "rendered")


if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6, int(sys.argv[3]) if len(sys.argv) > 3 else 1)
