"""One-off, 2026-12-03: the GRE Quant Udemy course became a 4-course series (24 full tests),
so "697 questions" in video descriptions is out of date.

For each video id: replace known old sentences with the new ones. Any video that still says
"697" after the known replacements is NOT updated; its description context is printed instead,
so the wording can be decided before a second run. Official YouTube Data API only.
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

API = "https://www.googleapis.com/youtube/v3"


def http(method, url, token=None, data=None, headers=None):
    h = dict(headers or {})
    if token:
        h["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"API error {e.code} on {method} {url.split('?')[0]}: {e.read().decode(errors='replace')[:800]}")


def access_token():
    body = urllib.parse.urlencode({
        "client_id": os.environ["YT_CLIENT_ID"].strip(),
        "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
        "refresh_token": os.environ["YT_REFRESH_TOKEN"].strip(),
        "grant_type": "refresh_token"}).encode()
    return http("POST", "https://oauth2.googleapis.com/token", data=body,
                headers={"Content-Type": "application/x-www-form-urlencoded"})["access_token"]

COURSE1 = "https://www.udemy.com/course/gre-quant-practice-tests/?referralCode=5FC4C07525EFE573E1D9"
REPL = [
    ("For timed practice in the real GRE format, my GRE Quant Practice course on Udemy has 697 questions: " + COURSE1,
     "For timed practice in the real GRE format, my GRE Quant Practice Tests courses on Udemy have 24 full-length tests, "
     "27 questions in 47 minutes each. Start with Course 1: " + COURSE1),
]
EXTRA = json.loads(sys.argv[2]) if len(sys.argv) > 2 else []
REPL += [tuple(x) for x in EXTRA]


def fix_comments(vid, tok):
    """Own top-level comments on the video: apply REPL; report anything still saying 697."""
    me = http("GET", f"{API}/channels?part=id&mine=true", tok)["items"][0]["id"]
    th = http("GET", f"{API}/commentThreads?part=snippet&videoId={vid}&maxResults=100&textFormat=plainText", tok)
    for t in th.get("items", []):
        c = t["snippet"]["topLevelComment"]
        s = c["snippet"]
        if s.get("authorChannelId", {}).get("value") != me or "697" not in s["textOriginal"]:
            continue
        txt = s["textOriginal"]
        for old, new in REPL:
            txt = txt.replace(old, new)
        if "697" in txt:
            print(vid, "COMMENT SKIPPED, says:", repr(s["textOriginal"][:600])); continue
        http("PUT", f"{API}/comments?part=snippet", tok,
             data=json.dumps({"id": c["id"], "snippet": {"textOriginal": txt}}).encode(),
             headers={"Content-Type": "application/json"})
        print(vid, "COMMENT UPDATED", c["id"])


def main():
    ids = sys.argv[1].split()
    tok = access_token()
    if os.environ.get("UNLIST"):
        for vid in ids:
            st = http("GET", f"{API}/videos?part=status&id={vid}", tok)["items"][0]["status"]
            body = {"id": vid, "status": {k: st[k] for k in ("embeddable", "license", "publicStatsViewable", "selfDeclaredMadeForKids") if k in st}}
            body["status"]["privacyStatus"] = "unlisted"
            http("PUT", f"{API}/videos?part=status", tok, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
            print(vid, "NOW", http("GET", f"{API}/videos?part=status&id={vid}", tok)["items"][0]["status"]["privacyStatus"])
        return
    if os.environ.get("COMMENTS"):
        for vid in ids:
            fix_comments(vid, tok)
        return
    for vid in ids:
        items = http("GET", f"{API}/videos?part=snippet&id={vid}", tok)["items"]
        if not items:
            print(vid, "NOT FOUND"); continue
        sn = items[0]["snippet"]
        d = sn.get("description", "")
        nd = d
        ti = sn["title"]
        for old, new in REPL:
            nd = nd.replace(old, new)
            ti = ti.replace(old, new)
        if "697" in nd + ti:
            i = nd.index("697") if "697" in nd else 0
            print(vid, "TITLE:", repr(ti))
            print(vid, "SKIPPED, still says 697 near:", repr(nd[max(0, i - 300):i + 200]))
            continue
        if nd == d and ti == sn["title"]:
            print(vid, "UNCHANGED (no old text)"); continue
        body = {"id": vid, "snippet": {"title": ti, "description": nd, "categoryId": sn["categoryId"],
                                       "tags": sn.get("tags", []), "defaultLanguage": sn.get("defaultLanguage", "en")}}
        if not sn.get("defaultLanguage"):
            body["snippet"].pop("defaultLanguage")
        http("PUT", f"{API}/videos?part=snippet", tok, data=json.dumps(body).encode(),
             headers={"Content-Type": "application/json"})
        check = http("GET", f"{API}/videos?part=snippet&id={vid}", tok)["items"][0]["snippet"]["description"]
        print(vid, "UPDATED" if check == nd and "697" not in check else "MISMATCH AFTER UPDATE")


if __name__ == "__main__":
    main()
