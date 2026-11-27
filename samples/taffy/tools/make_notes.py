#!/usr/bin/env python3
"""Generates the note sounds into ../assets: pluck_0.wav .. pluck_7.wav (a plucked string) and bell_0.wav .. bell_7.wav (a soft bell), the eight notes
of a C major scale from middle C. Plain synthesis, standard library only:

    python tools/make_notes.py

Replace any of them with a recording (WAV only) and the game uses it unchanged."""
import math, os, random, struct, wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
SCALE = [0, 2, 4, 5, 7, 9, 11, 12]          # semitones above middle C


def write(name, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    gain = 0.8 / peak
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1.0, min(1.0, s * gain)) * 32767)) for s in samples))


def pluck(freq, seconds):
    # Karplus-Strong: a burst of noise circulating in a delay line that loses a little each pass
    n = int(RATE / freq)
    rnd = random.Random(int(freq))
    line = [rnd.uniform(-1, 1) for _ in range(n)]
    out = []
    for i in range(int(seconds * RATE)):
        a = line[i % n]
        b = line[(i + 1) % n]
        line[i % n] = 0.996 * 0.5 * (a + b)
        out.append(a)
    fade = int(0.05 * RATE)
    for i in range(fade):
        out[-1 - i] *= i / fade
    return out


def bell(freq, seconds):
    partials = [(1.0, 1.0, 3.0), (2.76, 0.5, 4.5), (5.4, 0.25, 6.0), (8.93, 0.12, 8.0)]
    out = []
    for i in range(int(seconds * RATE)):
        t = i / RATE
        v = sum(amp * math.sin(2 * math.pi * freq * mult * t) * math.exp(-decay * t) for mult, amp, decay in partials)
        out.append(v * min(1.0, t / 0.004))
    return out


def pad():
    """An 8 second loop of slow chords (C major 7, A minor 7, F major 7, G sus), each fading in and out over 4 seconds so they overlap and the loop is seamless."""
    chords = [[130.81, 164.81, 196.0, 246.94], [110.0, 130.81, 164.81, 196.0], [87.31, 110.0, 130.81, 164.81], [98.0, 130.81, 146.83, 196.0]]
    length = 8.0
    out = []
    for i in range(int(length * RATE)):
        t = i / RATE
        v = 0.0
        for n, chord in enumerate(chords):
            local = (t - n * 2.0) % length
            if local < 4.0:
                env = math.sin(math.pi * local / 4.0) ** 2
                for f in chord:
                    v += env * (math.sin(2 * math.pi * f * t) + 0.3 * math.sin(2 * math.pi * f * 2 * t)) * 0.25
        out.append(v)
    write('ambient.wav', out)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n, semis in enumerate(SCALE):
        freq = 261.63 * 2 ** (semis / 12.0)
        write('pluck_%d.wav' % n, pluck(freq, 0.7))
        write('bell_%d.wav' % n, bell(freq * 2, 1.1))
    pad()
    print('notes written')
