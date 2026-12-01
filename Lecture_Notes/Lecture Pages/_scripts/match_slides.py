# Match each video frame to the closest slide from any deck; write "slide" (path) into frames.json when close.
# usage: python match_slides.py work_dir [threshold]
import sys, os, json, glob
import numpy as np
from PIL import Image

S = os.path.dirname(os.path.abspath(__file__))
wd = sys.argv[1]
thr = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0
fs = json.load(open(os.path.join(wd, "frames", "frames.json")))
slides = sorted(glob.glob(os.path.join(S, "slides_all", "d*_s_*.png")))

cache = os.path.join(S, "slides_all", "small.npy")
if os.path.exists(cache) and len(np.load(cache)) == len(slides):
    sl = np.load(cache)
else:
    sl = np.stack([np.asarray(Image.open(p).convert("L").resize((96, 54)), dtype=np.float32) for p in slides])
    np.save(cache, sl)

decks = np.array([os.path.basename(p)[:2] for p in slides])
dists = []
for f in fs:
    fr = np.asarray(Image.open(os.path.join(wd, "frames", f["file"])).convert("L").resize((96, 54)), dtype=np.float32)
    dists.append(np.abs(sl - fr).mean(axis=(1, 2)))
# the deck shown most in this lecture wins ties (the same slide can appear in two decks, e.g. the exam review)
hits = [decks[int(np.argmin(d))] for d in dists if d.min() < thr]
main = max(set(hits), key=hits.count) if hits else None
for f, d in zip(fs, dists):
    j = int(np.argmin(d))
    if main is not None:
        k = int(np.argmin(np.where(decks == main, d, 1e9)))
        if d[k] < thr and d[k] <= d[j] + 1.5:
            j = k
    f["slide"] = slides[j] if d[j] < thr else None
    f["slide_dist"] = round(float(d[j]), 1)
    f["slide_name"] = os.path.basename(slides[j])
json.dump(fs, open(os.path.join(wd, "frames", "frames.json"), "w"), indent=1)
print(os.path.basename(wd), "frames", len(fs), "slides matched", sum(1 for f in fs if f["slide"]))
