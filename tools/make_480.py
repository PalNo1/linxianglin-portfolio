"""把页面上用到的成片压成 480p 预览，原片不动。封面也不动。"""
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "media")
DST = os.path.join(ROOT, "media", "480")
os.makedirs(DST, exist_ok=True)

html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
codes = sorted(set(re.findall(r"media/([a-z]\d+)\.mp4", html)))


def probe(path):
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height", "-of", "csv=p=0", path,
    ], text=True).strip()
    w, h = out.split(",")[:2]
    return int(w), int(h)


def encode(code):
    src = os.path.join(SRC, code + ".mp4")
    dst = os.path.join(DST, code + ".mp4")
    w, h = probe(src)
    if w >= h:
        vf = "scale=-2:480:flags=lanczos" if h > 480 else "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    else:
        vf = "scale=480:-2:flags=lanczos" if w > 480 else "scale=trunc(iw/2)*2:trunc(ih/2)*2"
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", src,
        "-map", "0:v:0", "-map", "0:a:0?", "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-profile:v", "high",
        "-pix_fmt", "yuv420p", "-crf", "30", "-maxrate", "650k", "-bufsize", "1300k",
        "-g", "48", "-c:a", "aac", "-b:a", "64k", "-ac", "2",
        "-movflags", "+faststart", dst,
    ], check=True)
    before = os.path.getsize(src)
    after = os.path.getsize(dst)
    print("{0}  {1}x{2}  {3:.1f}MB -> {4:.1f}MB".format(code, w, h, before / 1e6, after / 1e6))


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(encode, codes))
