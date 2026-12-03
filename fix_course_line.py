"""One-off, 2026-12-03: the GRE Quant Udemy course became a 4-course series (24 full tests),
so "697 questions" in video descriptions is out of date.

For each video id: replace known old sentences with the new ones. Any video that still says
"697" after the known replacements is NOT updated; its description context is printed instead,
so the wording can be decided before a second run. Official YouTube Data API only.
"""
import json
import sys
import urllib.parse

from upload_short import http, access_token, API, EXPECTED_CHANNEL  # noqa: F401

COURSE1 = "https://www.udemy.com/course/gre-quant-practice-tests/?referralCode=5FC4C07525EFE573E1D9"
REPL = [
    ("For timed practice in the real GRE format, my GRE Quant Practice course on Udemy has 697 questions: " + COURSE1,
     "For timed practice in the real GRE format, my GRE Quant Practice Tests courses on Udemy have 24 full-length tests, "
     "27 questions in 47 minutes each. Start with Course 1: " + COURSE1),
]
EXTRA = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
REPL += [tuple(x) for x in EXTRA]


def main():
    ids = sys.argv[1].split()
    tok = access_token()
    for vid in ids:
        items = http("GET", f"{API}/videos?part=snippet&id={vid}", tok)["items"]
        if not items:
            print(vid, "NOT FOUND"); continue
        sn = items[0]["snippet"]
        d = sn.get("description", "")
        nd = d
        for old, new in REPL:
            nd = nd.replace(old, new)
        if "697" in nd:
            i = nd.index("697")
            print(vid, "SKIPPED, still says 697 near:", repr(nd[max(0, i - 300):i + 200]))
            continue
        if nd == d:
            print(vid, "UNCHANGED (no old text)"); continue
        body = {"id": vid, "snippet": {"title": sn["title"], "description": nd, "categoryId": sn["categoryId"],
                                       "tags": sn.get("tags", []), "defaultLanguage": sn.get("defaultLanguage", "en")}}
        if not sn.get("defaultLanguage"):
            body["snippet"].pop("defaultLanguage")
        http("PUT", f"{API}/videos?part=snippet", tok, data=json.dumps(body).encode(),
             headers={"Content-Type": "application/json"})
        check = http("GET", f"{API}/videos?part=snippet&id={vid}", tok)["items"][0]["snippet"]["description"]
        print(vid, "UPDATED" if check == nd and "697" not in check else "MISMATCH AFTER UPDATE")


if __name__ == "__main__":
    main()
