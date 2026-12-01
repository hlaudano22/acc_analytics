# Pull one screenshot per screen change from a lecture video (keyframes only, fast).
# usage: python frames.py video.mp4 out_dir
import sys, os, json
import av
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

c = av.open(src)
st = c.streams.video[0]
st.codec_context.skip_frame = "NONKEY"

samples = []  # (t, small_gray, frame_image)
last_t = -99
for fr in c.decode(st):
    t = float(fr.pts * st.time_base)
    if t - last_t < 2:
        continue
    last_t = t
    img = fr.to_image()
    small = np.asarray(img.convert("L").resize((96, 54)), dtype=np.float32)
    samples.append((t, small, img))
c.close()
print("samples", len(samples))

# group consecutive samples that look the same; keep a group if it lasts 8+ seconds
groups = []
cur = [samples[0]]
for s in samples[1:]:
    if np.abs(s[1] - cur[-1][1]).mean() > 4.0:
        groups.append(cur)
        cur = [s]
    else:
        cur.append(s)
groups.append(cur)

kept = []
prev_small = None
for g in groups:
    dur = g[-1][0] - g[0][0]
    if dur < 8 and len(groups) > 1:
        continue
    mid = g[len(g) // 2]
    # skip if it looks like the last kept screen (came back to same view)
    if prev_small is not None and np.abs(mid[1] - prev_small).mean() < 4.0:
        kept[-1]["end"] = g[-1][0]
        continue
    name = "f_%05d.jpg" % int(g[0][0])
    mid[2].save(os.path.join(out, name), quality=88)
    np.save(os.path.join(out, name + ".npy"), mid[1])
    kept.append({"start": g[0][0], "end": g[-1][0], "file": name})
    prev_small = mid[1]

json.dump(kept, open(os.path.join(out, "frames.json"), "w"), indent=1)
print("kept", len(kept))
