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

# the same sound as an Ogg Vorbis file (needs `pip install soundfile`)
try:
    import numpy as np
    import soundfile as sf
    t = np.arange(frames) / rate
    both = np.stack([0.5 * np.sin(2 * np.pi * 440 * t), 0.25 * np.sin(2 * np.pi * 880 * t)], axis=1)
    ogg = os.path.join(here, '..', 'assets', 'test_stereo.ogg')
    sf.write(ogg, both, rate, format='OGG', subtype='VORBIS')
    print('wrote', os.path.normpath(ogg))
    mp3 = os.path.join(here, '..', 'assets', 'test_stereo.mp3')
    sf.write(mp3, both, rate, format='MP3')
    print('wrote', os.path.normpath(mp3))
except ImportError:
    print('soundfile is not installed: test_stereo.ogg was not made')

# the .m4a / .mp4 test files need ffmpeg (pip install imageio-ffmpeg), e.g.:
#   ffmpeg -i assets/test_stereo.wav -c:a aac -b:a 128k assets/test_stereo.m4a   (and a copy named test_stereo.mp4)
