"""Original machine sound and offline narration. Stereo at 48 kHz."""

import json
import subprocess as sp
import sys
from pathlib import Path

import numpy as np
from lines import segments
from scipy.io.wavfile import read, write
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import foley as fx
from foley import add, knock, noise, sr, thunk, times, travel

work = Path("build/reach")
out = Path("review/EXP01_百米机械臂")
out.mkdir(parents=True, exist_ok=True)
fx.out = np.zeros((54 * sr, 2))


def trim(y, s):
    # Tighten only established inter-clause pauses. Keep consonants intact.
    envelope = maximum_filter1d(abs(y), int(0.043 * s))
    active = (envelope > 0.004).astype(int)
    gaps = np.where(np.diff(active) < 0)[0]
    onset = np.where(np.diff(active) > 0)[0]
    for i in gaps[::-1]:
        following = onset[onset > i]
        if len(following) and following[0] - i > 0.224 * s:
            k = int(s * 0.096)
            y = np.concatenate([y[: i + k], y[following[0] - k :]])
    return y


def narrate(i, a, b):
    s, y = read(work / f"cn/vo{i}.wav")
    y = trim(y, s)
    span = b - a
    rate = max(1.026, len(y) / s / (span - 0.19))
    z = sp.check_output(
        [
            "ffmpeg",
            "-loglevel",
            "error",
            "-threads",
            "1",
            "-f",
            "f32le",
            "-ar",
            str(s),
            "-i",
            "-",
            "-af",
            f"atempo={rate:.6f}",
            "-ar",
            str(sr),
            "-f",
            "f32le",
            "-",
        ],
        input=y.astype("<f4").tobytes(),
    )
    speech = np.frombuffer(z, "<f4").astype(float)
    assert len(speech) <= sr * (span - 0.069)
    speech = sosfilt(butter(2, 68, btype="highpass", fs=sr, output="sos"), speech)
    speech += sosfilt(butter(1, [1700, 4100], btype="bandpass", fs=sr, output="sos"), speech) * 0.11
    speech *= 0.148 / np.std(speech)
    speech = np.tanh(1.2 * speech)
    speech[:240] *= np.linspace(0, 1, 240)
    speech[-480:] *= np.linspace(1, 0, 480)
    begin = a + min((span - len(speech) / sr) * 0.35, 0.15)
    return begin, speech, rate


def rush(at, dur, power, x=0):
    t = times(dur)
    add(at, (noise(t, 76, 377) + 0.32 * noise(t, 620, 3540)) * np.sin(np.pi * t / dur) ** 1.6, power, x)


def metal(at, gain=1, x=0):
    knock(at, 0.56 * gain, 1.07, x)
    thunk(at, 0.35 * gain)
    t = times(0.48)
    y = np.sin(2 * np.pi * 760 * t) + 0.26 * np.sin(2 * np.pi * 1822 * t)
    add(at, y * np.exp(-19 * t) * 0.086, gain, x)


def motor(a, d, v, p):
    travel(a, d, v, 0, p)
    t = times(d)
    add(
        a,
        (noise(t, 110, 622) * 0.36 + noise(t, 570, 2701) * 0.15) * np.sin(np.pi * t / d) ** 0.75,
        v * 0.55,
        p,
    )


def blink(at, len_s=0.18):
    t = times(len_s)
    add(at, np.sin(t * 2 * np.pi * 1320) * np.sin(t / len_s * np.pi) ** 2, 0.051)


# Distant water and turbine rumble.
for side in [-0.79, 0.79]:
    t = times(54)
    add(0, noise(t, 53, 270) + noise(t, 660, 2740) * 0.24, 0.012, side)
for start, len_s in [(0, 3.6), (30.42, 7), (37.36, 7.34), (44.9, 2.9)]:
    rush(start, len_s, 0.053, 0.28)
motor(0, 3.64, 0.28, 0.22)
for a in np.arange(0.11, 3.5, 0.171):
    knock(a, 0.074, 0.71, 0.38)
rush(1.13, 1.04, 0.124, -0.22)
metal(3.66, 0.78)
motor(4.07, 0.99, 0.33, -0.21)
blink(4.82)
rush(4.73, 0.61, 0.106)
metal(6.11, 0.74, -0.45)
motor(6.14, 1.81, 0.42, 0.24)
metal(7.94, 0.52, 0.40)
travel(8.21, 0.49, 0.46, 2)
metal(8.71, 0.82, 0.16)
motor(8.77, 0.67, 0.46, -0.15)
motor(9.51, 1.11, 0.38, -0.44)
metal(10.62, 0.63, -0.45)
motor(10.77, 3.47, 0.42, 0.05)
for a in np.arange(11.26, 14.21, 0.22):
    knock(a, 0.118, 0.97, 0.12)
rush(12.53, 0.62, 0.099)
metal(14.24, 0.76, 0.48)
travel(14.33, 0.53, 0.3, 2, 0.22)
metal(14.89, 0.87, 0.40)
motor(15.03, 1.05, 0.54, 0.12)
metal(16.16, 0.88, -0.23)
for a in [16.32, 16.85, 17.58, 18.41]:
    knock(a, 0.32, 0.59, -0.45)
t = times(2.31)
add(
    16.16,
    (noise(t, 134, 311) * 0.51 + np.sin(t * 2 * np.pi * (244 + 32 * t) + 2 * np.sin(20 * t)))
    * np.sin(t / 2.31 * np.pi) ** 1.53,
    0.082,
    -0.43,
)
thunk(18.8, 0.45)
rush(20.32, 0.69, 0.111)
for a in (20.86, 22.22, 23.69):
    knock(a, 0.49, 1.43)
    blink(a + 0.017, 0.093)
travel(28.22, 1.72, 0.61, 2, -0.3)
for m in range(9):
    knock(28.54 + 0.147 * m, 0.18, 1.31, -0.29)
metal(29.94, 1.01, -0.32)
blink(30.01)
motor(30.47, 6.27, 0.51, 0.43)
for j in range(33):
    k = j / 33
    knock(30.79 + (k * 0.68 + k * k * 0.32) * 5.9, 0.116, 0.92, 0.14 + 0.46 * k)
rush(32.61, 0.77, 0.18, -0.51)
rush(34.72, 1.12, 0.145, 0.46)
metal(36.72, 0.79, 0.52)
t = times(4.22)
q = np.sin(2 * np.pi * (213 * t - 12 * t * t + 0.25 * np.sin(21 * t)))
add(36.87, (0.34 * noise(t, 85, 479) + q) * np.sin(np.pi * t / 4.22) ** 1.4, 0.096, 0.22)
travel(38.51, 0.51, 0.49, 2)
metal(38.99, 0.74, 0.19)
blink(39.14)
blink(39.42)
rush(41.11, 0.76, 0.15)
motor(44.81, 2.89, 0.58, -0.35)
for j in range(17):
    knock(45.01 + 0.15 * j, 0.13, 0.67)
rush(45.30, 1.29, 0.188, -0.4)
rush(46.51, 1.01, 0.148, 0.21)
metal(47.70, 0.88, -0.2)
motor(47.74, 1.74, 0.43, 0.39)
metal(49.49, 0.73, 0.48)
travel(49.76, 0.49, 0.43, 2)
metal(50.26, 0.91, 0.30)
motor(50.31, 0.68, 0.43, 0.17)
motor(51.05, 1.13, 0.39, -0.21)
metal(52.21, 0.66, -0.27)
blink(53.60, 0.176)
# A centered speech channel with gentle compression and room for consonants.
narration = np.zeros(sr * 54)
records = []
for i, (a, b, caption) in enumerate(segments):
    start, y, rate = narrate(i, a, b)
    pos = round(sr * start)
    narration[pos : pos + len(y)] = y
    records.append([i, round(start, 3), round(start + len(y) / sr, 3), round(rate, 3)])
    print(records[-1], flush=True)
for delay, v in [(962, 0.055), (1924, 0.035)]:
    fx.out[delay:] += v * fx.out[:-delay, ::-1]
activity = uniform_filter1d(maximum_filter1d(np.abs(narration), 5500), 3821)
fx.out *= 0.96 - np.minimum(0.62, activity * 1.63)[:, None]
fx.out[:650] *= np.linspace(0, 1, 650)[:, None]
fx.out[-9100:] *= np.linspace(1, 0, 9100)[:, None]


def save(name, samples):
    write(str(work / name), sr, (np.tanh(samples) * 27900).astype(np.int16))


save("fx.wav", fx.out)
save("mix.wav", fx.out + narration[:, None])
(work / "timing.json").write_text(json.dumps(records))
