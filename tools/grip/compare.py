"""Check audio payload, frame times and similarity between the two delivery encodes."""

import hashlib
import json
import subprocess as sp
from pathlib import Path

import numpy as np

root = Path("review/EXP02_四吸盘送餐车")


def inspect(name):
    f = root / name
    ff = ["ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-i", f]
    frames = json.loads(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-show_packets",
                "-show_entries",
                "packet=pts_time",
                "-of",
                "json",
                f,
            ]
        )
    )["packets"]
    pts = sorted(float(row["pts_time"]) for row in frames)
    assert len(pts) == 1416 and np.allclose(pts, np.arange(1416) / 24, atol=1e-6, rtol=0)
    audio = sp.check_output(ff + ["-vn", "-c:a", "copy", "-f", "adts", "-"])
    rgb = sp.check_output(
        ff + ["-an", "-vf", "scale=144:256:flags=area,format=rgb24", "-f", "rawvideo", "-"]
    )
    video = np.frombuffer(rgb, np.uint8).reshape(1416, 256, 144, 3)
    return hashlib.sha256(audio).hexdigest(), video


a, main = inspect("final.mp4")
b, light = inspect("light.mp4")
assert a == b
print("AAC payload (ADTS)", a)
error = []
for p, q in zip(main, light):
    diff = p.astype(np.float32) - q
    error.append(np.mean(diff * diff))
psnr = 10 * np.log10(255**2 / np.maximum(error, 1e-10))
print("144x256 frame PSNR minimum/median (dB)", round(psnr.min(), 2), round(np.median(psnr), 2))
print("Lowest similarity at frame", int(np.argmin(psnr)))
assert min(psnr) > 28
