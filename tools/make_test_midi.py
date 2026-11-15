#!/usr/bin/env python3
"""Writes assets/test.mid for the MIDI tests: 100 bpm, 480 ticks to a beat, two channels.

   beat 0     C4 (60) on channel 0, velocity 100, ends at beat 1 (a note off)
   beat 1     E4 (64) on channel 1, velocity 80, ends at beat 2 (a note on with velocity 0, the other way of saying note off)
   beat 1.5   G4 (67) on channel 0, velocity 127, ends at beat 2.5 (a note off)
   beat 3     C5 (72) on channel 0, velocity 90, never ended: it lasts until the end of the track at beat 4
Standard library only."""
import os
import struct


def vlq(n):
    out = [n & 0x7F]
    n >>= 7
    while n:
        out.append((n & 0x7F) | 0x80)
        n >>= 7
    return bytes(reversed(out))


def track(events):
    data = b''.join(vlq(delta) + body for delta, body in events)
    return b'MTrk' + struct.pack('>I', len(data)) + data


tempo = int(60000000 / 100)
t0 = track([(0, bytes([0xFF, 0x51, 0x03]) + tempo.to_bytes(3, 'big')), (0, bytes([0xFF, 0x2F, 0x00]))])
t1 = track([
    (0, bytes([0x90, 60, 100])),
    (480, bytes([0x80, 60, 0])),
    (0, bytes([0x91, 64, 80])),
    (240, bytes([0x90, 67, 127])),
    (240, bytes([0x91, 64, 0])),
    (240, bytes([0x80, 67, 0])),
    (240, bytes([0x90, 72, 90])),
    (480, bytes([0xFF, 0x2F, 0x00])),
])
here = os.path.dirname(os.path.abspath(__file__))
path = os.path.join(here, '..', 'assets', 'test.mid')
with open(path, 'wb') as f:
    f.write(b'MThd' + struct.pack('>IHHH', 6, 1, 2, 480) + t0 + t1)
print('wrote', os.path.normpath(path))
