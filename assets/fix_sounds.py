import math
import struct
import wave
from pathlib import Path

current = Path(__file__).resolve().parent
SOUNDS_DIR = current / "sounds" if current.name == "assets" else current / "assets" / "sounds"
SOUNDS_DIR.mkdir(parents=True, exist_ok=True)
RATE = 22050

def make_wav(name, tones):
    path = SOUNDS_DIR / name
    with wave.open(str(path), "w") as f:
    f.setnchannels(1)
    f.setsampwidth(2)
    f.setframerate(RATE)
    data = bytearray()
    for f1, f2, dur, vol in tones:
        n = int(RATE * dur)
        for i in range(n):
            p = i / n
            freq = f1 + (f2 - f1) * p
            val = vol * math.sin(2 * math.pi * freq * (i / RATE)) * (1 - p)
            data.extend(struct.pack("<h", int(val * 32767)))
        f.writeframes(bytes(data))
    print(name, "->", path.stat().st_size, "байт")

make_wav("jump.wav", [(300, 720, 0.15, 0.3)])
make_wav("bonus.wav", [(660, 660, 0.1, 0.3), (990, 990, 0.14, 0.3)])
make_wav("drop.wav", [(550, 260, 0.11, 0.25)])
make_wav("hit.wav", [(220, 85, 0.32, 0.35)])
make_wav(
    "bgm.wav",
    [
        (659, 659, 0.22, 0.12), (659, 659, 0.22, 0.12), (659, 659, 0.44, 0.12),
        (659, 659, 0.22, 0.12), (659, 659, 0.22, 0.12), (659, 659, 0.44, 0.12),
        (659, 659, 0.22, 0.12), (784, 784, 0.22, 0.12), (523, 523, 0.33, 0.12),
        (587, 587, 0.15, 0.12), (659, 659, 0.65, 0.12),
    ],
)
