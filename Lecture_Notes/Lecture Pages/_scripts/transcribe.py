# Transcribe lecture videos with faster-whisper small.en, same format as the existing transcripts.
# usage: python transcribe.py 9.1 9.3 ...   (reads video/<date>.mp4, writes transcripts/<date>.txt)
import sys, os
from faster_whisper import WhisperModel

S = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(S, "transcripts"), exist_ok=True)
model = WhisperModel(os.path.join(S, "model"), device="cpu", compute_type="int8", cpu_threads=8)

import av, numpy as np

def load_audio(path):
    # decode to 16 kHz mono float32 (faster-whisper's own loader breaks with this PyAV version)
    c = av.open(path)
    rs = av.AudioResampler(format="s16", layout="mono", rate=16000)
    chunks = []
    for fr in c.decode(audio=0):
        for r in rs.resample(fr):
            chunks.append(r.to_ndarray().reshape(-1))
    for r in rs.resample(None):
        chunks.append(r.to_ndarray().reshape(-1))
    c.close()
    return np.concatenate(chunks).astype(np.float32) / 32768.0

def stamp(t):
    t = int(t)
    h, m, s = t // 3600, (t % 3600) // 60, t % 60
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)

for date in sys.argv[1:]:
    out = os.path.join(S, "transcripts", date + ".txt")
    if os.path.exists(out):
        continue
    segs, info = model.transcribe(load_audio(os.path.join(S, "video", date + ".mp4")), language="en", vad_filter=True, beam_size=5)
    m, d = date.split(".")
    lines = ["COMM 5559 Accounting Analytics, recording uploaded %s/%s (Kaltura upload date), auto-generated with faster-whisper small.en, may contain errors" % (m, d), ""]
    para, start = [], None
    for sg in segs:
        if start is None:
            start = sg.start
        para.append(sg.text.strip())
        if sg.end - start >= 60:
            lines += ["[%s] %s" % (stamp(start), " ".join(para)), ""]
            para, start = [], None
    if para:
        lines += ["[%s] %s" % (stamp(start), " ".join(para)), ""]
    open(out + ".tmp", "w", encoding="utf8").write("\n".join(lines))
    os.replace(out + ".tmp", out)
    print(date, "done", flush=True)
