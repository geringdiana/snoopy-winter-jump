import math
import struct
import wave


def make(name, freq, sec):
    with wave.open("assets/sounds/" + name, "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(22050)
        for i in range(int(22050 * sec)):
            v = int(8000 * math.sin(2 * math.pi * freq * i / 22050))
            f.writeframes(struct.pack("<h", v))


make("jump.wav", 520, 0.15)
make("bonus.wav", 880, 0.2)
make("drop.wav", 340, 0.15)
make("hit.wav", 150, 0.3)
make("bgm.wav", 440, 1.5)
print("ГОТОВО!")
