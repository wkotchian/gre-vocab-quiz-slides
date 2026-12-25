#!/usr/bin/env python3
"""Cartoon-first vocab videos (Vince approved 2026-12-25): 12 finished videos in cartoons/, posted in every
other daily quiz slot on YouTube Shorts and Instagram Reels, to compare with the quiz videos.

pick(...) returns the next cartoon to post, or None when today's slot belongs to a quiz. When all 12 are out it
always returns None, so both daily jobs go back to quizzes by themselves. To stop early, set STOP = True.
Log lines read "UPLOADED CARTOON #..." and "POSTED CARTOON REEL #...": never "UPLOADED #" or "POSTED REEL #",
because the quiz scripts use those numbers to find their place in queue.json.
"""
import json, os, re
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
STOP = False
START = datetime(2026, 12, 26, 8, 0, tzinfo=timezone.utc)  # midnight Pacific, Dec 26, 2026
ITEMS = json.load(open(os.path.join(HERE, "cartoons", "cartoons.json"), encoding="utf-8"))
BY_NUM = {c["num"]: c for c in ITEMS}
YT_TITLE = re.compile(r"^([A-Z]+) meaning: GRE vocab cartoon\b")
IG_CAPTION = re.compile(r"^([A-Z]+) \([a-z]+\): ")
BY_WORD = {c["word"].upper(): c for c in ITEMS}


def path(c):
    return os.path.join(HERE, "cartoons", f"{c['num']:04d}-{c['word']}.mp4")


def num_from(pattern, text):
    m = pattern.match(text or "")
    c = BY_WORD.get(m.group(1)) if m else None
    return c["num"] if c else None


def logged(name, tag):
    try:
        with open(os.path.join(HERE, name), encoding="utf-8") as f:
            return {int(n) for n in re.findall(re.escape(tag) + r" #(\d+) ", f.read())}
    except FileNotFoundError:
        return set()


def pick(done, last_was_cartoon, now=None):
    now = now or datetime.now(timezone.utc)
    if STOP or now < START or last_was_cartoon:
        return None
    return next((c for c in ITEMS if c["num"] not in done), None)


def yt_meta(c):
    word = c["word"].upper()
    ct = "vocab-cartoon-short"
    title = f"{word} meaning: GRE vocab cartoon #Shorts"
    desc = (f"{word} ({c['pos']}): {c['definition']}.\nThink: {c['think']}\n\n{c['sentence']}\n\n"
            "Learn 1,200+ GRE words with funny cartoons in the GRE Vocab Cartoons app.\n"
            f"iPhone and iPad: https://apps.apple.com/app/id1527155688?pt=121940396&ct={ct}\n"
            "Android: https://play.google.com/store/apps/details?id=co.thkp.gre_flashcards.pro"
            f"&referrer=utm_source%3Dyoutube%26utm_medium%3Dshorts%26utm_campaign%3D{ct}\n\n"
            "More free GRE help: https://vincekotchian.com/gre/free-gre-resources/\n\n"
            "#GRE #GREvocabulary #GREprep #vocabulary #Shorts")
    return title, desc


def ig_caption(c):
    return (f"{c['word'].upper()} ({c['pos']}): {c['definition']}.\n\nThink: {c['think']}\n\n{c['sentence']}\n\n"
            "Hundreds more cartoons like this are in the GRE Vocab Cartoons app. Link in bio.\n\n"
            "#GRE #GREvocabulary #GREprep #vocabulary #testprep #reels")
