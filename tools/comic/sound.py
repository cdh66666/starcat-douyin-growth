"""Non-musical procedural Foley for the first Starcat Workshop comic."""

import sys
from pathlib import Path

import numpy as np
from scipy.io.wavfile import write
from scipy.signal import iirpeak, lfilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import foley as fx
from foley import add, knock, noise, pop, sr, swish, thunk, times, travel

fx.out = np.zeros((29 * sr, 2))
pi = np.pi


def creature(a, d, freq, end, duck=False, strength=0.24, pan=0):
    """A short, non-verbal animal call from a glottal oscillator and two resonators."""
    t = times(d)
    x = t / d
    curve = (freq + (end - freq) * x) * (1 + 0.36 * np.sin(pi * x) + 0.027 * np.sin(117 * t))
    phi = np.cumsum(2 * pi * curve / sr)
    q = sum(np.sin(phi * n) / n**0.95 for n in range(1, 12))
    q += noise(t, 450, 4100) * (0.18 if duck else 0.042)
    freqs = (1130, 2010) if duck else (953, 2700)
    q = 0.22 * q + sum(lfilter(*iirpeak(f, 4.5, fs=sr), q) for f in freqs)
    if duck:
        q *= 1 + 0.27 * np.sin(278 * t)
    y = q * np.sin(pi * x) ** 0.51
    add(a, y / (y.std() + 0.000001), strength * 0.40, pan)


def snap(a, k=1, vol=0.68, p=0):
    knock(a, vol, k, p)
    thunk(a, 0.26 * vol)


def wet(a, k=1, v=0.48, p=0):
    t = times(0.125)
    y = (np.sin(2 * pi * (k * 620 * t - 1400 * t * t)) + 0.31 * noise(t, 608, 3107)) * np.exp(-t * 49)
    add(a, y, v, p)


def fizz(a, d, v=0.2, pan=0):
    t = times(d)
    k = t / d
    add(a, noise(t, 1600, 9460) * np.sin(pi * k) ** 1.7, v * 0.47, pan)


def gust(a, d, v, pan=0):
    t = times(d)
    k = t / d
    q = (0.6 * noise(t, 88, 570) + 0.39 * noise(t, 805, 3575)) * (0.85 + 0.11 * np.sin(t * 44))
    add(a, q * np.sin(pi * k) ** 1.3, v, pan)


def rotor(a, d, v, rate):
    t = times(d)
    k = t / d
    env = np.minimum(1, np.minimum(12 * k, 13 * (1 - k)))
    speed = rate * (0.22 + 0.78 * np.minimum(1, k * 3.2) ** 0.6)
    phase = np.cumsum(speed * 2 * pi / sr)
    q = (noise(t, 220, 932) * 0.19 + noise(t, 1300, 5100) * 0.07) * (0.68 + 0.32 * np.sin(phase))
    q += 0.187 * np.sin(3 * phase) + 0.07 * np.sin(9 * phase)
    add(a, q * env, v, -0.34)


for side in [-0.6, 0.6]:
    t = times(29)
    add(0, noise(t, 68, 321) + noise(t, 800, 3300) * 0.22, 0.006, side)
# Spoon, hungry chirrup and a sizzling tongue.
snap(0.07, 1.82, 0.49)
wet(0.19)
swish(0.24, 0.88, 0.19)
creature(0.29, 0.57, 449, 555)
fizz(0.94, 0.77, 0.087)
for m in range(5):
    wet(1.14 + 0.104 * m, 1.22 + 0.07 * m, 0.121)
snap(1.75, 0.67, 1.05)
thunk(1.76, 0.59)
creature(1.77, 0.86, 698, 317, False, 0.47)
fizz(1.75, 0.81, 0.31)
for m in range(4):
    wet(2.56 + 0.162 * m, 0.97 - m * 0.086, 0.3, (-1) ** m * 0.26)
for j in range(3):
    gust(3.29 + j * 0.555, 0.54, 0.182, 0.3)
    fizz(3.33 + j * 0.555, 0.45, 0.102, 0.08)
creature(5.03, 0.44, 336, 172, False, 0.22)
gust(5.12, 0.51, 0.14)
snap(5.75, 1.72, 0.64)
pop(5.75)
t = times(0.84)
add(
    5.75,
    np.sin(2 * pi * t * 1471) * np.exp(-6 * t) + 0.51 * np.sin(2 * pi * t * 3316) * np.exp(-10 * t),
    0.163,
)
creature(6.07, 0.55, 492, 727, False, 0.28)
# Assembly and torque.
swish(6.76, 0.47, 0.32)
snap(7.02, 1.17, 0.73)
for a, p, k in [(7.53, -0.31, 1.25), (8.07, 0.35, 1.05), (8.42, 0, 0.81)]:
    swish(a - 0.32, 0.32, 0.31)
    snap(a, k, 0.85, p)
travel(8.49, 0.42, 0.54, 2)
for i in range(4):
    knock(8.62 + 0.073 * i, 0.41, 1.48)
snap(9.19, 0.85, 0.78)
rotor(9.19, 2.84, 0.45, 33)
pop(9.38)
creature(9.69, 0.36, 352, 437, False, 0.24)
creature(10.58, 0.42, 533, 309, False, 0.26)
creature(11.01, 0.23, 245, 275, True, 0.19, 0.67)
fizz(11.28, 0.55, 0.062)
swish(11.65, 0.46, 0.24)
snap(11.84, 1.53, 0.62)
travel(12.28, 0.74, 0.35, 2)
for m in range(6):
    knock(12.38 + 0.102 * m, 0.43, 1.13)
snap(13.02, 1.02, 1.18)
thunk(13.02, 0.26)
# The gale pans toward the duck, with a brief pause at the apex.
rotor(13.45, 1.95, 0.72, 80)
gust(13.36, 1.34, 0.196, -0.34)
creature(13.8, 0.44, 341, 173, True, 0.29, 0.73)
snap(14.42, 1.21, 0.73)
creature(14.54, 0.58, 558, 709, False, 0.32)
swish(14.64, 0.74, 0.34)
thunk(15.33, 0.44)
for a, p in [(15.27, -0.84), (15.66, -0.28), (16.12, 0.2), (16.52, 0.85)]:
    gust(a, 0.56, 0.165, p)
t = times(1.41)
add(15.4, np.sin(2 * pi * (1012 * t - 260 * t * t)) * np.sin(pi * t / 1.41) ** 2, 0.069, 0.3)
creature(16.98, 0.69, 172, 251, True, 0.22, 0.52)
swish(17.12, 0.75, 0.28)
wet(17.92, 0.83, 0.77, 0.2)
thunk(17.92, 0.61)
snap(17.92, 0.74, 0.69)
for m in range(4):
    wet(18.29 + 0.19 * m, 0.64 + 0.17 * (m % 2), 0.52, 0.2)
    fizz(18.28 + 0.19 * m, 0.16, 0.146, 0.2)
# Empty spoon. Dry phone click, bird babble, doorstep queue.
snap(19.17, 1.81, 0.52)
for j in range(2):
    wet(19.99 + j * 0.41, 0.95 - 0.12 * j, 0.24)
creature(19.95, 0.85, 454, 157, False, 0.29)
snap(21.06, 1.46, 0.67)
for m in range(3):
    creature(21.22 + 0.17 * m, 0.15, 216 + 28 * m, 201, True, 0.23, 0.13)
for m in range(6):
    creature(21.91 + 0.223 * m, 0.218, 218 + 33 * (m % 3), 273 if m % 2 else 184, True, 0.22, 0.13)
swish(23.22, 0.49, 0.22)
snap(23.49, 1.12, 1.07)
for j in range(8):
    a = 23.64 + j * 0.109
    snap(a, 1.43 + 0.06 * j, 0.32, (-1) ** j * 0.58)
    for n in range(3):
        creature(
            a + 0.34 * n, 0.192 + j * 0.009, 164 + 19 * j, 184 + 25 * j, True, 0.104, (-1) ** j * 0.65
        )
snap(24.79, 0.8, 0.96)
thunk(24.79, 0.45)
creature(25.15, 0.51, 390, 621, False, 0.24, -0.38)
swish(25.88, 0.46, 0.25)
snap(26.12, 1.71, 0.59)
for a in (26.45, 26.96):
    snap(a, 1.24, 0.61)
    pop(a)
creature(27.45, 0.54, 364, 543, False, 0.24)
for m in range(3):
    creature(28.04 + m * 0.21, 0.18, 172 + 11 * m, 211, True, 0.21, 0.46)
swish(28.68, 0.32, 0.19)
for delay, gain in [(530, 0.074), (1131, 0.061), (2254, 0.035)]:
    fx.out[delay:] += gain * fx.out[:-delay, ::-1]
fx.out[-4200:] *= np.linspace(1, 0, 4200)[:, None]
fx.out[:120] *= np.linspace(0, 1, 120)[:, None]
write("build/comic/sound.wav", sr, (21100 * np.tanh(1.96 * fx.out)).astype(np.int16))
