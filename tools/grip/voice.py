"""Local offline Mandarin voice, no API. Model assets are never committed."""

import os
from pathlib import Path

import numpy as np
import sherpa_onnx as so
from lines import segments
from scipy.io.wavfile import write

work = Path("build/grip")
(work / "cn").mkdir(parents=True, exist_ok=True)
p = Path(os.getenv("KOKORO_DIR", Path("build/reach") / "kokoro-int8-multi-lang-v1_1"))


def asset(name):
    return str(p / name)


kokoro = so.OfflineTtsKokoroModelConfig(
    model=asset("model.int8.onnx"),
    voices=asset("voices.bin"),
    tokens=asset("tokens.txt"),
    lexicon=asset("lexicon-zh.txt"),
)
conf = so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=kokoro, num_threads=2))
assert conf.validate()
tts = so.OfflineTts(conf)
for i, (a, b, words) in enumerate(segments):
    if os.getenv("ONLY") and str(i) not in os.environ["ONLY"].split(","):
        continue
    script = words.replace("|", "")
    wave = tts.generate(script, sid=70, speed=1.02)
    y = np.array(wave.samples, dtype=np.float32)
    assert len(y) > 1000
    ix = np.where(abs(y) > 0.006)[0]
    y = y[max(0, ix[0] - 1600) : ix[-1] + 3800]
    print(i, round(len(y) / wave.sample_rate, 2), "slot", round(b - a, 2), script, flush=True)
    write(work / f"cn/vo{i}.wav", wave.sample_rate, y)
