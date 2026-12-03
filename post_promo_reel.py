#!/usr/bin/env python3
"""One-off: post the GRE Quant Practice course promo video (Dec 2026) as an Instagram Reel.

Usage:  IG_TOKEN=... python3 -I post_promo_reel.py [--dry-run]

The video and cover are served from vincekotchian.com (the same files embedded on the site),
so the licensed music never goes into this public repo.

Safety rules built in:
  * official Instagram API only (graph.instagram.com) - no browser automation
  * refuses to post if a recent post already has this caption's first line (no double post)
  * stops on any API error instead of retrying in a loop; the token is never printed
"""
import json, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://graph.instagram.com/v23.0"
VIDEO = "https://vincekotchian.com/media/g2inbio0/gre-quant-practice-promo.mp4"
COVER = "https://vincekotchian.com/media/j4cbpjm2/gre-quant-practice-promo-poster.jpg"
FIRST = "GRE math questions are sneaky. So I wrote 697 sneaky ones."
CAPTION = (
    FIRST + "\n\n"
    "My new course, GRE Quant Practice Tests, has 6 timed practice tests with 697 math questions. "
    "Every answer choice has an explanation, including why the tempting wrong answers are wrong.\n\n"
    "It's on Udemy: search Vince Kotchian GRE Quant.\n\n"
    "#GRE #GREQuant #GREPrep #GREMath #GradSchool"
)


def call(method, path, token, **params):
    params["access_token"] = token
    data = urllib.parse.urlencode(params).encode()
    url = f"{API}/{path}"
    req = urllib.request.Request(url + "?" + data.decode()) if method == "GET" else urllib.request.Request(url, data=data, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"API error {e.code} on {method} {path}: {e.read().decode(errors='replace').replace(token, '<token>')}")
    except urllib.error.URLError as e:
        sys.exit(f"Network error on {method} {path}: {str(e).replace(token, '<token>')}")


def main():
    import os
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        sys.exit("IG_TOKEN is not set")
    me = call("GET", "me", token, fields="user_id,username")
    uid = me["user_id"]
    print("account:", me["username"])
    recent = call("GET", f"{uid}/media", token, fields="caption", limit=50).get("data", [])
    if any((m.get("caption") or "").startswith(FIRST) for m in recent):
        print("SKIP: promo Reel already posted")
        return
    if "--dry-run" in sys.argv:
        print("DRY RUN: would post\n" + CAPTION)
        return
    c = call("POST", f"{uid}/media", token, media_type="REELS", video_url=VIDEO, cover_url=COVER,
             caption=CAPTION, share_to_feed="true")["id"]
    for _ in range(60):
        st = call("GET", c, token, fields="status_code")["status_code"]
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            sys.exit(f"container status {st}")
        time.sleep(5)
    else:
        sys.exit("container never finished processing")
    pub = call("POST", f"{uid}/media_publish", token, creation_id=c)
    link = call("GET", pub["id"], token, fields="permalink").get("permalink")
    print(f"POSTED PROMO REEL: {link}")


if __name__ == "__main__":
    main()
