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
        # 原片来自切片拼接，时间戳不均匀，手机上播几秒就会音画漂移。
        # 统一重打成恒定 24 帧、音画都从 0 开始，不再直接拷贝。
        if w >= h:
            vf = "scale=-2:720:flags=lanczos,fps=24,setpts=PTS-STARTPTS" if h > 720 else "scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=24,setpts=PTS-STARTPTS"
        else:
            vf = "scale=720:-2:flags=lanczos,fps=24,setpts=PTS-STARTPTS" if w > 720 else "scale=trunc(iw/2)*2:trunc(ih/2)*2,fps=24,setpts=PTS-STARTPTS"
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf,
            "-af", "aresample=async=1:first_pts=0,asetpts=PTS-STARTPTS",
            "-fps_mode", "cfr", "-c:v", "libx264", "-preset", "veryfast", "-profile:v", "high",
            "-bf", "0", "-g", "48", "-b:v", "900k", "-maxrate", "1300k", "-bufsize", "1800k",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2",
            "-shortest", "-muxdelay", "0", "-muxpreload", "0", "-avoid_negative_ts", "make_zero",
            "-movflags", "+faststart", "-video_track_timescale", "12288", "-use_editlist", "0", dst,
        ], check=True)
    t = dur * (seg - 0.5) / 5
    pst = os.path.join(POSTER, f"{code.lower()}.jpg")
    vf = "scale=-2:540" if w > h else "scale=540:-2"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", src, "-frames:v", "1", "-vf", vf, "-q:v", "4", pst], check=True)
    meta[code] = {"w": w, "h": h, "dur": round(dur)}
    print(code, w, h, round(dur), f"{mbps:.1f}Mbps")

with open(os.path.join(ROOT, "tools", "media.json"), "w") as f:
    json.dump(meta, f, indent=1)
