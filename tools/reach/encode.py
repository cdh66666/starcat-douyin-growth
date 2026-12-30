"""Overlay at output resolution. Each half is independently encoded for fast review."""

import argparse
import subprocess as sp

from titles import base, cover, out, title


def frame_count(file):
    return int(
        sp.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v",
                "-count_packets",
                "-show_entries",
                "stream=nb_read_packets",
                "-of",
                "csv=p=0",
                file,
            ]
        )
    )


def encode(lo, hi, replacements):
    path = base / f"part{lo}.mp4"
    inputs = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        "1080x1920",
        "-r",
        "24",
        "-i",
        "pipe:0",
        "-threads",
        "2",
    ]
    if lo:
        inputs += ["-ss", str(lo / 24)]
    inputs += ["-i", str(base / "scene.mkv")]
    prev = "orig"
    stages = [f"[1:v]trim=end_frame={hi - lo},settb=1/24,setpts=N[orig]"]
    for j, (start, file) in enumerate(replacements, 2):
        size = frame_count(file)
        assert lo <= start < start + size <= hi
        inputs += ["-threads", "1", "-i", file]
        stages.extend(
            [
                f"[{j}:v]settb=1/24,setpts=N+{start - lo}[alt{j}]",
                f"[{prev}][alt{j}]overlay=format=rgb:repeatlast=0:eof_action=pass:enable=between(n\\,{start - lo}\\,{start - lo + size - 1})[r{j}]",
            ]
        )
        prev = f"r{j}"
    # One-frame shutter trail on fast movements only. Exclude cut frames.
    blur = (
        "between(n,3,39)+between(n,265,306)"
        if not lo
        else "between(n,68,115)+between(n,413,433)+between(n,437,465)"
    )
    stages.append(f"[{prev}]format=gbrp,tmix=frames=2:weights='1 5':enable='{blur}',format=rgb24[pic]")
    stages.append(
        "[pic][0:v]overlay=format=rgb:shortest=1,scale=out_color_matrix=bt709,format=yuv420p,eq=contrast=1.045:saturation=1.065[v]"
    )
    cmd = inputs + [
        "-filter_complex_threads",
        "2",
        "-filter_complex",
        ";".join(stages),
        "-map",
        "[v]",
        "-an",
        "-c:v",
        "libx264",
        "-crf",
        "17",
        "-preset",
        "veryfast",
        "-threads",
        "3",
        "-g",
        "48",
        "-maxrate",
        "8800k",
        "-bufsize",
        "16M",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-r",
        "24",
        "-frames:v",
        str(hi - lo),
        str(path),
    ]
    with sp.Popen(cmd, stdin=sp.PIPE) as proc:
        for i in range(lo, hi):
            proc.stdin.write(title(i).tobytes())
            if i % 48 == 0:
                print("Frame", i, flush=True)
        proc.stdin.close()
        assert proc.wait() == 0
    assert frame_count(path) == hi - lo


def mux():
    (base / "cut.txt").write_text("file part0.mp4\nfile part672.mp4\n")
    sp.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            base / "cut.txt",
            "-i",
            base / "mix.wav",
            "-map",
            "0:v",
            "-map",
            "1:a",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            out / "final.mp4",
        ],
        check=True,
    )
    assert frame_count(out / "final.mp4") == 1296


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--part", choices=["a", "b", "mux", "all"], default="all")
    parser.add_argument(
        "--replace", action="append", default=[], help="start_frame:path to replacement take"
    )
    args = parser.parse_args()
    replacements = [(int(z.split(":")[0]), z.split(":", 1)[1]) for z in args.replace]
    if args.part in ("a", "all"):
        cover()
        encode(0, 672, [(i, f) for i, f in replacements if i < 672])
    if args.part in ("b", "all"):
        encode(672, 1296, [(i, f) for i, f in replacements if i >= 672])
    if args.part in ("mux", "all"):
        mux()
