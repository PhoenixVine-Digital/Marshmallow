"""Makes assets/test_stereo.wav for the audio tests: 0.2 s at 22050 Hz, stereo 16 bit.
Left is a 440 Hz sine of amplitude 0.5, right a 880 Hz sine of amplitude 0.25 (so a test can tell the two sides apart)."""
import math
import os
import struct
import wave

rate = 22050
frames = int(rate * 0.2)
here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, '..', 'assets', 'test_stereo.wav')
with wave.open(path, 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(rate)
    data = bytearray()
    for i in range(frames):
        t = i / rate
        data += struct.pack('<hh', int(0.5 * math.sin(2 * math.pi * 440 * t) * 32767), int(0.25 * math.sin(2 * math.pi * 880 * t) * 32767))
    w.writeframes(bytes(data))
print('wrote', os.path.normpath(path))
