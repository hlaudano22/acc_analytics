# Build the study-page HTML for one lecture, then print it to PDF with headless Edge.
# usage: python build_pages.py work_dir out_root
# content.json: {title, subtitle, format, header, sections: [{t, h, blocks: [{img: frame index or null, p: [[who, text]]}]}]}
# who is "Prof" (no label shown) or "Note" (italic, for condensed student questions).
import sys, os, json, html, subprocess
from PIL import Image

wd, out_root = sys.argv[1], sys.argv[2]
c = json.load(open(os.path.join(wd, "content.json"), encoding="utf8"))
fs = json.load(open(os.path.join(wd, "frames", "frames.json")))

name = "%s (%s)" % (c["title"], c["format"])
site = os.path.join(out_root, "_html", c["title"])
img_dir = os.path.join(site, "img")
os.makedirs(img_dir, exist_ok=True)

def place_image(i):
    f = fs[i]
    if f.get("slide"):
        src = f["slide"]
        out = os.path.basename(src).replace(".png", ".jpg")
    else:
        src = os.path.join(wd, "frames", f["file"])
        out = f["file"]
    Image.open(src).convert("RGB").save(os.path.join(img_dir, out), quality=85)
    return "img/" + out, bool(f.get("slide"))

e = html.escape
parts = []
for s in c["sections"]:
    parts.append('<section><h2>%s <span class="ts">[%s]</span></h2>' % (e(s["h"]), e(s["t"])))
    for b in s["blocks"]:
        # each screen sits right above the text that goes with it
        if b.get("img") is not None:
            path, is_slide = place_image(b["img"])
            parts.append('<figure class="%s"><img src="%s"></figure>' % ("slide" if is_slide else "screen", path))
        for who, text in b["p"]:
            cls = ' class="note"' if who == "Note" else ""
            parts.append("<p%s>%s</p>" % (cls, e(text)))
    parts.append("</section>")

page = """<!doctype html><html><head><meta charset="utf-8"><title>%s</title>
<style>
@page { size: letter; margin: 0.6in 0.65in; }
body { font-family: "Times New Roman", serif; font-size: 12pt; line-height: 1.4; color: #000; background: #fff; max-width: 7.2in; margin: 0 auto; }
h1, h2 { font-family: Arial, sans-serif; font-weight: bold; }
h1 { font-size: 18pt; margin: 0 0 4pt; }
.sub { font-size: 12.5pt; margin: 0 0 4pt; }
.hdr { font-size: 10pt; font-style: italic; margin: 0 0 14pt; }
h2 { font-size: 13pt; margin: 18pt 0 6pt; break-after: avoid; }
.ts { font-weight: normal; font-size: 10.5pt; }
figure { margin: 8pt 0 6pt; break-inside: avoid; break-after: avoid; }
figure img { display: block; width: 100%%; border: 0.5pt solid #999; }
figure.slide img { max-height: 3.2in; width: auto; max-width: 100%%; }
figure.screen img { max-height: 4.2in; width: auto; max-width: 100%%; }
p { margin: 0 0 7pt; }
p.note { font-style: italic; font-size: 11pt; }
</style></head><body>
<h1>%s</h1>
<p class="sub">%s (%s)</p>
<p class="hdr">%s</p>
%s
</body></html>""" % (e(name), e(c["title"]), e(c["subtitle"]), e(c["format"]), e(c["header"]), "\n".join(parts))

html_path = os.path.join(site, "index.html")
open(html_path, "w", encoding="utf8").write(page)

pdf_path = os.path.join(out_root, name + ".pdf")
edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
prof = os.path.join(os.environ["TEMP"], "edge_pdf_profile")
subprocess.run([edge, "--headless", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + prof,
                "--print-to-pdf=" + pdf_path, "file:///" + html_path.replace("\\", "/")], timeout=180)
print(pdf_path, os.path.getsize(pdf_path))
