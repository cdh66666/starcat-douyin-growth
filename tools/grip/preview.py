"""Four self-contained animated previews and a contact sheet for desktop review."""

import os
import subprocess as sp
import sys
from pathlib import Path

from PIL import Image, ImageDraw
from titles import base, font, out

d = Path(os.environ.get("PREVIEW_DIR", base / "preview"))
d.mkdir(parents=True, exist_ok=True)


def convert(video, seek, seconds, index):
    fname = d / f"Starcat-City02-{index}.gif"
    for width, rate in [(306, 8), (270, 8), (252, 6), (234, 6)]:
        h = width * 16 // 9
        vf = f"fps={rate},scale={width}:{h}:flags=lanczos,split[v][p];[p]palettegen=max_colors=192[p2];[v][p2]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle"
        sp.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-threads",
                "2",
                "-y",
                "-ss",
                str(seek),
                "-i",
                video,
                "-filter_complex_threads",
                "1",
                "-filter_complex",
                f"[0:v]trim=duration={seconds},setpts=PTS-STARTPTS," + vf,
                "-an",
                "-loop",
                "0",
                fname,
            ],
            check=True,
        )
        if fname.stat().st_size < 10_000_000:
            break
    with Image.open(fname) as im:
        frames = im.n_frames
        assert im.is_animated and frames == seconds * rate and im.info["loop"] == 0
        ms = 0
        for j in range(frames):
            im.seek(j)
            im.load()
            ms += im.info["duration"]
        assert abs(ms - 1000 * seconds) <= 20 and fname.stat().st_size < 10_000_000
        print(fname, width, h, frames, ms, fname.stat().st_size, flush=True)


def board(v):
    frames = [22, 126, 223, 284, 476, 556, 757, 963, 1109, 1282, 1341, 1403]
    script = "+".join(f"eq(n\\,{n})" for n in frames)
    w, h = 432, 768
    raw = sp.check_output(
        [
            "ffmpeg",
            "-v",
            "error",
            "-threads",
            "2",
            "-i",
            v,
            "-an",
            "-vf",
            f"select={script},scale={w}:{h}:flags=lanczos",
            "-fps_mode",
            "passthrough",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-",
        ]
    )
    step = w * h * 3
    assert len(raw) == step * len(frames)
    sheet = Image.new("RGB", (w * 4 + 50, h * 3 + 40), "#070e17")
    for j, n in enumerate(frames):
        im = Image.frombytes("RGB", (w, h), raw[step * j : step * (j + 1)])
        draw = ImageDraw.Draw(im)
        draw.text(
            (30, h - 40),
            f"00:{n // 24:02d}.{n % 24 * 100 // 24:02d}",
            font=font(20),
            fill="#ffffff",
            stroke_width=2,
            stroke_fill="#111724",
        )
        sheet.paste(im, ((j % 4) * (w + 10) + 10, (j // 4) * (h + 10) + 10))
    sheet.save(d / "Starcat-City02-storyboard.jpg", quality=96, subsampling=0)
    sheet.thumbnail((945, 1260))
    sheet.save(base / "board.jpg", quality=92)


if __name__ == "__main__":
    video = out / "final.mp4"
    if len(sys.argv) > 1:
        if sys.argv[1] == "first":
            convert(base / "part0.mp4", 0, 15, 1)
            convert(base / "part0.mp4", 15, 15, 2)
        if sys.argv[1] == "last":
            convert(base / "part720.mp4", 0, 15, 3)
            convert(base / "part720.mp4", 15, 14, 4)
        if sys.argv[1] == "board":
            board(video)
    else:
        board(video)
        for j, (p, q) in enumerate([(0, 15), (15, 15), (30, 15), (45, 14)], 1):
            convert(video, p, q, j)
