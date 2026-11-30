"""把网盘拉下来的原片整理成网页用的 mp4 + 封面图。

用法：python3 tools/prepare_media.py /tmp/lxl/raw
"""
import json, os, subprocess, sys

RAW = sys.argv[1] if len(sys.argv) > 1 else "/tmp/lxl/raw"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, "media")
POSTER = os.path.join(ROOT, "img", "v")
os.makedirs(MEDIA, exist_ok=True)
os.makedirs(POSTER, exist_ok=True)

# 封面取第几段（把片长分 5 段，取该段中点），挑的是不剧透、不露骨、主体清楚的那一帧
POSTER_AT = {
    "A1": 3, "A2": 2, "A3": 3, "A4": 2, "A5": 3, "A6": 2, "A7": 1, "A8": 1, "A9": 1,
    "B1": 3, "B2": 4, "B3": 4, "B4": 4, "B5": 3, "B6": 1, "B7": 1,
    "C1": 4, "C2": 5, "C3": 2, "C4": 2, "C5": 1, "C6": 2, "C7": 4, "C8": 1,
    "D1": 1, "D2": 1, "D3": 1, "D4": 3, "D5": 2, "D6": 3, "D7": 3, "D8": 5, "D9": 2, "D10": 1, "D11": 1,
}


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height:format=duration", "-of", "json", path,
    ])
    j = json.loads(out)
    s = j["streams"][0]
    return s["width"], s["height"], float(j["format"]["duration"])


meta = {}
for code, seg in POSTER_AT.items():
    src = os.path.join(RAW, f"{code}.mp4")
    dst = os.path.join(MEDIA, f"{code.lower()}.mp4")
    w, h, dur = probe(src)
    mbps = os.path.getsize(src) * 8 / dur / 1e6
    if not os.path.exists(dst):
        if min(w, h) > 720 or mbps > 3:
            vf = "scale=-2:720" if w > h else "scale=720:-2"
            subprocess.run([
                "ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf,
                "-c:v", "libx264", "-preset", "medium", "-crf", "24", "-maxrate", "2500k", "-bufsize", "5000k",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", dst,
            ], check=True)
        else:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-c", "copy", "-movflags", "+faststart", dst], check=True)
    t = dur * (seg - 0.5) / 5
    pst = os.path.join(POSTER, f"{code.lower()}.jpg")
    vf = "scale=-2:540" if w > h else "scale=540:-2"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "4", pst], check=True)
    meta[code] = {"w": w, "h": h, "dur": round(dur)}
    print(code, w, h, round(dur), f"{mbps:.1f}Mbps")

with open(os.path.join(ROOT, "tools", "media.json"), "w") as f:
    json.dump(meta, f, indent=1)
