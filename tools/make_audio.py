#!/usr/bin/env python3
"""Generates Marshmallow's placeholder audio into ../assets: music.wav (a loopable 16 second tune)
and the sound effects jump.wav, land.wav, hit.wav, dash.wav, win.wav. Plain synthesis, standard library only:

    python tools/make_audio.py

Replace any of the files with real recordings (WAV only: the JDK decodes nothing else) and the game
picks them up unchanged."""
import math, os, random, struct, wave

RATE = 22050
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')


def write(name, samples):
    peak = max(1e-9, max(abs(s) for s in samples))
    scale = min(1.0, 0.85 / peak) if peak > 0.85 else 1.0
    with wave.open(os.path.join(OUT, name), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b''.join(struct.pack('<h', int(max(-1.0, min(1.0, s * scale)) * 32767)) for s in samples))
    print(name, len(samples) / RATE, 's')


def tri(phase):
    return 2.0 * abs(2.0 * (phase - math.floor(phase + 0.5))) - 1.0


def note(freq, length, kind='sine', attack=0.01, release=0.15):
    n = int(length * RATE)
    out = []
    for i in range(n):
        t = i / RATE
        ph = freq * t
        if kind == 'sine':
            v = math.sin(2 * math.pi * ph)
        elif kind == 'tri':
            v = tri(ph)
        else:
            v = 1.0 if (ph % 1.0) < 0.5 else -1.0
        env = min(1.0, t / attack) * min(1.0, (length - t) / release)
        out.append(v * max(0.0, env))
    return out


def mix_into(buf, start, samples, gain):
    for i, s in enumerate(samples):
        j = start + i
        if j < len(buf):
            buf[j] += s * gain


def hz(semitones_from_a4):
    return 440.0 * 2 ** (semitones_from_a4 / 12.0)


def music():
    bpm = 120
    beat = 60.0 / bpm
    bars = 8                      # 8 bars of 4 beats = 16 seconds
    total = int(bars * 4 * beat * RATE)
    buf = [0.0] * total
    # chords in C major pentatonic-ish flavour: C, Am, F, G (each two bars), as semitones from A4
    chords = [
        (-21, [-9, -5, -2]),      # C: root C3, arpeggio C4 E4 G4
        (-24, [-12, -9, -5]),     # Am: root A2, arp A3 C4 E4
        (-28, [-16, -12, -9]),    # F: root F2, arp F3 A3 C4
        (-26, [-14, -10, -7]),    # G: root G2, arp G3 B3 D4
    ]
    for bar in range(bars):
        root, arp = chords[(bar // 2) % 4]
        bar_start = int(bar * 4 * beat * RATE)
        # bass: a long note per bar
        mix_into(buf, bar_start, note(hz(root), 4 * beat * 0.98, 'tri', 0.02, 0.3), 0.55)
        # arpeggio: eighth notes up and back
        order = [0, 1, 2, 1, 0, 1, 2, 1]
        for k, idx in enumerate(order):
            start = bar_start + int(k * 0.5 * beat * RATE)
            mix_into(buf, start, note(hz(arp[idx] + 12), 0.5 * beat * 0.9, 'sine', 0.01, 0.12), 0.32)
        # a soft pad two octaves above on the downbeat of each bar
        mix_into(buf, bar_start, note(hz(arp[2] + 24), 4 * beat * 0.95, 'sine', 0.3, 0.6), 0.08)
        # a tiny melody on the second bar of each chord
        if bar % 2 == 1:
            tune = [(arp[2] + 24, 1.0), (arp[1] + 24, 0.5), (arp[0] + 24, 0.5), (arp[1] + 24, 1.0), (arp[2] + 24, 1.0)]
            at = 0.0
            for semis, dur in tune:
                mix_into(buf, bar_start + int(at * beat * RATE), note(hz(semis), dur * beat * 0.9, 'tri', 0.01, 0.1), 0.2)
                at += dur
    # the file ends on silence-ish samples so the loop point is click free
    fade = int(0.01 * RATE)
    for i in range(fade):
        buf[total - 1 - i] *= i / fade
        buf[i] *= i / fade
    write('music.wav', buf)


def jump():
    n = int(0.22 * RATE)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / RATE
        f = 300 + 700 * (t / 0.22)
        ph += f / RATE
        out.append(math.sin(2 * math.pi * ph) * (1 - t / 0.22) ** 1.5 * min(1.0, t / 0.005))
    write('jump.wav', out)


def land():
    n = int(0.18 * RATE)
    rnd = random.Random(7)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / RATE
        f = 120 - 70 * (t / 0.18)
        ph += f / RATE
        thud = math.sin(2 * math.pi * ph)
        noise = rnd.uniform(-1, 1) * math.exp(-t * 40)
        out.append((thud * 0.9 + noise * 0.4) * math.exp(-t * 18))
    write('land.wav', out)


def hit():
    n = int(0.35 * RATE)
    out = []
    ph = 0.0
    for i in range(n):
        t = i / RATE
        f = 420 * (1 - t / 0.35 * 0.7)
        ph += f / RATE
        sq = 1.0 if (ph % 1.0) < 0.5 else -1.0
        wob = 0.6 + 0.4 * math.sin(2 * math.pi * 30 * t)
        out.append(sq * wob * 0.5 * (1 - t / 0.35) * min(1.0, t / 0.003))
    write('hit.wav', out)


def dash():
    n = int(0.2 * RATE)
    rnd = random.Random(11)
    out = []
    lp = 0.0
    for i in range(n):
        t = i / RATE
        # noise that gets brighter as it goes (a whoosh): a one pole filter whose cutoff rises
        k = 0.15 + 0.7 * (t / 0.2)
        lp += k * (rnd.uniform(-1, 1) - lp)
        out.append(lp * math.sin(math.pi * t / 0.2) * 1.6)
    write('dash.wav', out)


def win():
    notes = [(-9, 0.12), (-5, 0.12), (-2, 0.12), (3, 0.5)]   # C4 E4 G4 C5
    total = int(sum(d for _, d in notes) * RATE) + int(0.3 * RATE)
    buf = [0.0] * total
    at = 0.0
    for semis, dur in notes:
        length = dur + (0.3 if dur > 0.3 else 0.0)
        mix_into(buf, int(at * RATE), note(hz(semis), max(length, 0.15), 'tri', 0.005, 0.1), 0.5)
        mix_into(buf, int(at * RATE), note(hz(semis + 12), max(length, 0.15), 'sine', 0.005, 0.1), 0.25)
        at += dur
    write('win.wav', buf)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    music()
    jump()
    land()
    hit()
    dash()
    win()
