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

work = Path("build/grip")
out = Path("review/EXP02_四吸盘送餐车")
out.mkdir(parents=True, exist_ok=True)
fx.out = np.zeros((48 * sr, 2))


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


# Pressure seal, small rubber lip and valve pulse.
def contact(at, x, power=1):
    t = times(0.16)
    pulse = np.sin(2 * np.pi * (95 * t + 2.8 * (1 - np.exp(-48 * t)))) * np.exp(-29 * t)
    add(at, pulse + 0.135 * noise(t, 660, 2830) * np.exp(-24 * t), 0.29 * power, x)
    knock(at + 0.014, 0.117 * power, 0.74, x)


def valve(at, dur, x=0, volume=0.038):
    t = times(dur)
    hiss = noise(t, 3300, 7700) * 0.65 + noise(t, 1110, 2680)
    add(at, hiss * np.sin(np.pi * t / dur) ** 0.58, volume, x)


for side in (-0.8, 0.8):
    t = times(48)
    add(0, noise(t, 51, 226) + 0.16 * noise(t, 814, 3810), 0.011, side)
# Match plant phase in wall.h. Chamber seals at the end of the swing.
for a, b, speed in [
    (0, 4, 1.61),
    (4, 6.6, 0.94),
    (6.6, 9.25, 0.832),
    (26.8, 30, 2.5),
    (41, 42.48, 0.52),
]:
    motor(a, b - a, 0.205, 0.1)
    k = 0
    while a + (0.25 * k + 0.24) / speed < b:
        hit = a + (0.25 * k + 0.24) / speed
        x = 0.31 if k % 4 in (0, 3) else -0.31
        if a == 6.6:
            x = -x
        valve(a + 0.25 * k / speed, 0.11, x, 0.027)
        contact(hit, x, 0.64 if a == 26.8 else 0.91)
        k += 1
rush(1.90, 1.56, 0.11, -0.31)
thunk(4, 0.257)
blink(4.19, 0.105)
blink(4.35, 0.105)
rush(6.4, 0.49, 0.093)
motor(9.29, 1.03, 0.277, -0.2)
contact(10.31, -0.11, 1.23)
valve(10.34, 1.47, -0.19, 0.049)
rush(11.83, 0.73, 0.099, 0.22)
rush(14.79, 0.7, 0.10, -0.2)
knock(15.20, 0.21, 0.88, 0.19)
t = times(2.56)
add(18.5, (noise(t, 112, 810) + 0.33 * noise(t, 1792, 4660)) * np.sin(t * np.pi / 2.56), 0.034, -0.19)
for i in range(21):
    t = times(0.066)
    add(
        18.54 + 0.116 * i,
        np.sin(2 * np.pi * (t * (427 + i * 12) + 2890 * t * t)) * np.exp(-44 * t),
        0.055,
        0.42 * np.sin(i),
    )
for a in [21.15, 21.46, 21.77, 22.08]:
    blink(a, 0.08)
t = times(1.62)
y = np.sin(2 * np.pi * (615 * t - 136 * t * t) + 4 * np.sin(34 * t))
add(23.64, (y * 0.66 + noise(t, 106, 1450) * 0.54) * np.sin(np.pi * t / 1.62), 0.113, 0.19)
rush(24.27, 0.98, 0.111)
metal(25.25, 0.95)
knock(25.38, 0.354, 0.62, -0.16)
rush(26.48, 1.2, 0.108, -0.45)
rush(28.05, 1.91, 0.097, 0.24)
motor(30.05, 0.934, 0.36, 0.34)
contact(31, 0.28)
for a in [31.08, 31.34, 32.13]:
    fx.buzz(a)
valve(31.09, 1.51, 0.49, 0.043)
valve(32.52, 2.9, -0.22, 0.062)
knock(35.5, 0.33, 0.74)
valve(35.56, 2.54, 0.35, 0.015)
motor(38.01, 1.55, 0.39, 0.39)
contact(39.61, 0.32, 1.23)
blink(39.71, 0.159)
rush(40.92, 0.48, 0.068)
# Doorbell resonance, incoming note, then a long hollow knock.
t = times(1.14)
add(
    42.56, (np.sin(552 * t * 2 * np.pi) + 0.32 * np.sin(1463 * t * 2 * np.pi)) * np.exp(-3.6 * t), 0.119
)
fx.buzz(43.53)
blink(44.92)
rush(45.26, 0.69, 0.083)
for a in [46.78, 46.98, 47.26]:
    knock(a, 0.32, 0.63, 0.51)
    thunk(a, 0.111)
# A centered speech channel with gentle compression and room for consonants.
wall_track = fx.out
fx.out = np.zeros((59 * sr, 2))
fx.out[: 4 * sr] = wall_track[: 4 * sr]
fx.out[10 * sr : 54 * sr] = wall_track[4 * sr :]
for j in [4, 54]:
    fx.out[(j * sr - 1200) : j * sr] *= np.linspace(1, 0, 1200)[:, None]
fx.out[10 * sr : 10 * sr + 1200] *= np.linspace(0, 1, 1200)[:, None]
for j, d in [(4, 6), (54, 5)]:
    for side in [-0.64, 0.64]:
        z = times(d)
        add(j, noise(z, 110, 340) * np.sin(z * np.pi / d), 0.021, side)
rush(4, 2.66, 0.074, -0.41)
rush(6.56, 2.17, 0.097, 0.21)
thunk(8.626, 0.31)
fx.buzz(8.88)
fx.buzz(9.17)
motor(54, 2.17, 0.32, 0.27)
for k in range(9):
    knock(54.05 + 0.19 * k, 0.073, 0.71, 0.31)
metal(56.21, 0.74)
rush(56.31, 1.18, 0.109, -0.36)
blink(57.49)
blink(58.34)
narration = np.zeros(sr * 59)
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
