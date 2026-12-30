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
        inputs += ["-ss", "24"]
    inputs += ["-i", str(base / "scene.mkv")]
    prev = "orig"
    stages = ["[1:v]trim=end_frame=576,settb=1/24,setpts=N[orig]"]
    for j, (start, file) in enumerate(replacements, 2):
        size = frame_count(file)
        assert 0 <= start < start + size <= 576
        inputs += ["-threads", "1", "-i", file]
        stages.extend(
            [
                f"[{j}:v]settb=1/24,setpts=N+{start}[alt{j}]",
                f"[{prev}][alt{j}]overlay=format=rgb:repeatlast=0:eof_action=pass:enable=between(n\\,{start}\\,{start + size - 1})[r{j}]",
            ]
        )
        prev = f"r{j}"
    city_input = 2 + len(replacements)
    inputs += ["-threads", "2", "-i", "build/city/scene.mkv"]
    if lo:
        stages += [
            f"[{city_input}:v]trim=start_frame=144:end_frame=264,settb=1/24,setpts=N[end]",
            f"[{prev}][end]concat=n=2:v=1:a=0,settb=1/24,setpts=N[full]",
        ]
    else:
        stages += [
            f"[{city_input}:v]trim=end_frame=144,settb=1/24,setpts=N[port]",
            f"[{prev}]split[begin][body]",
            "[begin]trim=end_frame=96,setpts=PTS-STARTPTS[pre]",
            "[body]trim=start_frame=96,setpts=PTS-STARTPTS[post]",
            "[pre][port][post]concat=n=3:v=1:a=0,settb=1/24,setpts=N[full]",
        ]
    prev = "full"
    # One-frame shutter trail on fast movements only. Exclude cut frames.
    blur = (
        "between(n,2,48)+between(n,52,91)+between(n,305,363)"
        if not lo
        else "between(n,2,29)+between(n,69,105)+between(n,109,142)"
    )
    # Keep the original clock and switch on the mixed branch only inside a shot.
    # Some tmix versions repeat the first frame when disabled on a cut.
    stages.append(f"[{prev}]format=rgb24,split[sharp][moving]")
    stages.append("[moving]format=gbrp,tmix=frames=2:weights='1 5',format=rgb24[trail]")
    stages.append(f"[sharp][trail]overlay=format=rgb:enable='{blur}'[pic]")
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
    (base / "cut.txt").write_text("file part0.mp4\nfile part720.mp4\n")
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
    assert frame_count(out / "final.mp4") == 1416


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
        encode(0, 720, [(i, f) for i, f in replacements if i < 576])
    if args.part in ("b", "all"):
        encode(720, 1416, [(i - 576, f) for i, f in replacements if i >= 576])
    if args.part in ("mux", "all"):
        mux()
