# Download the screen-share video (largest flavor) for each lecture from Kaltura.
# usage: python grab_videos.py "10.20=1_9kpswcp3" "10.15=1_id7d55pc" ...
import sys, os, json, urllib.request

S = os.path.dirname(os.path.abspath(__file__))
KS = open(os.path.join(S, "ks.txt")).read().strip()
API = "https://www.kaltura.com/api_v3/service/"

def call(path):
    with urllib.request.urlopen(API + path + "&format=1&ks=" + KS) as r:
        return json.load(r)

def best_flavor(eid):
    fl = [f for f in call("flavorAsset/action/getByEntryId?entryId=" + eid) if f.get("status") == 2]
    fl.sort(key=lambda f: f.get("width") or 0, reverse=True)
    return fl[0] if fl else None

os.makedirs(os.path.join(S, "video"), exist_ok=True)
for arg in sys.argv[1:]:
    date, eid = arg.split("=")
    out = os.path.join(S, "video", date + ".mp4")
    if os.path.exists(out) and os.path.getsize(out) > 1e7:
        print(date, "already have"); continue
    e = call("baseEntry/action/get?entryId=" + eid)
    cands = [eid] + ([e["parentEntryId"]] if e.get("parentEntryId") else [])
    best = None
    for c in cands:
        f = best_flavor(c)
        if f and (best is None or (f.get("width") or 0) > (best[1].get("width") or 0)):
            best = (c, f)
    c, f = best
    url = ("https://www.kaltura.com/p/771032/sp/77103200/playManifest/entryId/%s/format/url/protocol/https/flavorId/%s/ks/%s/a.mp4"
           % (c, f["id"], KS))
    urllib.request.urlretrieve(url, out)
    print(date, c, f.get("width"), f.get("height"), os.path.getsize(out), e.get("duration"), flush=True)
