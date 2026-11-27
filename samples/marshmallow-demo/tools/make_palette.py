#!/usr/bin/env python3
"""Generates the terrain colour palette assets/palette.png (32 x 32). The terrain mesh looks its colour up here instead of using a texture: across
(left to right) the way the surface faces, from straight down through a vertical wall to straight up, and down the image the height in the world,
from the bottom of the world (top row) to the top.

    python tools/make_palette.py

Edit the colours below (or paint your own 32 x 32 image) to change the whole look of the world."""
import os, struct, zlib

SIZE = 32
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'palette.png')


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def colour(u, v):
    # facing: u 0 = down, 0.5 = wall, 1 = up. v 0 = bottom of the world, 1 = top.
    frosting_low = (150, 222, 176)      # mint
    frosting_high = (255, 196, 222)     # pink: the highest islands are frosted pink
    wall_low = (238, 205, 190)          # peach
    wall_high = (255, 240, 220)         # cream
    under = (126, 104, 176)             # lavender rock underneath
    top = mix(frosting_low, frosting_high, smooth((v - 0.6) / 0.35))
    wall = mix(wall_low, wall_high, smooth(v / 0.8))
    c = mix(under, wall, smooth((u - 0.18) / 0.3))
    c = mix(c, top, smooth((u - 0.62) / 0.2))
    # the lower the world, the dimmer and bluer (a hint of distance below the clouds)
    fade = 1.0 - 0.28 * (1.0 - v)
    c = mix((90, 100, 160), c, fade)
    return tuple(int(max(0, min(255, round(x)))) for x in c)


def main():
    rows = []
    for y in range(SIZE):
        v = (y + 0.5) / SIZE
        rows.append(b'\x00' + b''.join(bytes(colour((x + 0.5) / SIZE, v)) for x in range(SIZE)))
    raw = b''.join(rows)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', SIZE, SIZE, 8, 2, 0, 0, 0)) \
        + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(OUT, 'wb').write(png)
    print('palette.png', SIZE, 'x', SIZE)


if __name__ == '__main__':
    main()
