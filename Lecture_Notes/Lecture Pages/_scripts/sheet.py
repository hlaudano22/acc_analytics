# Contact sheets (6 x 4 per image) plus a text list of frames for one lecture.
# usage: python sheet.py work_dir
import sys, os, json
from PIL import Image, ImageDraw, ImageFont

wd = sys.argv[1]
fs = json.load(open(os.path.join(wd, "frames", "frames.json")))
font = ImageFont.truetype("arial.ttf", 22)
W, H, cols, per = 480, 270, 4, 16
lines = []
for i, f in enumerate(fs):
    st, du = int(f["start"]), int(f["end"] - f["start"])
    lines.append("%d  start %d:%02d  lasts %ds  %s" % (i, st // 60, st % 60, du,
                 ("SLIDE " + f["slide_name"]) if f.get("slide") else "screenshot"))
open(os.path.join(wd, "frames_list.txt"), "w").write("\n".join(lines))
for k in range(0, len(fs), per):
    chunk = fs[k:k + per]
    rows = (len(chunk) + cols - 1) // cols
    sheet = Image.new("RGB", (W * cols, (H + 30) * rows), "white")
    d = ImageDraw.Draw(sheet)
    for j, f in enumerate(chunk):
        i = k + j
        src = f["slide"] if f.get("slide") else os.path.join(wd, "frames", f["file"])
        x, y = (j % cols) * W, (j // cols) * (H + 30)
        sheet.paste(Image.open(src).convert("RGB").resize((W - 6, H)), (x, y + 30))
        st = int(f["start"])
        d.text((x + 4, y + 4), "#%d  %d:%02d" % (i, st // 60, st % 60), fill="black", font=font)
    sheet.save(os.path.join(wd, "sheet_%02d.jpg" % (k // per)), quality=80)
print("sheets", (len(fs) + per - 1) // per)
