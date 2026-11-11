#!/usr/bin/env python3
"""Generates the placeholder block texture atlas assets/blocks.png: 4 by 4 tiles of 16 by 16 pixels.
Tile 0 grass top, 1 grass side, 2 dirt, 3 stone, 4 sand (the rest are magenta, unused).

    python tools/make_blocks.py

Replace it with real pixel art of the same layout and the game uses it as is."""
import os, random, struct, zlib

TILE = 16
GRID = 4
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'blocks.png')


def noisy(rnd, base, spread):
    return tuple(max(0, min(255, c + rnd.randint(-spread, spread))) for c in base)


def tile(kind, rnd):
    px = []
    for y in range(TILE):
        row = []
        for x in range(TILE):
            if kind == 0:
                row.append(noisy(rnd, (88, 150, 60), 14))
            elif kind == 1:
                row.append(noisy(rnd, (88, 150, 60), 14) if y < 4 else noisy(rnd, (121, 85, 58), 12))
            elif kind == 2:
                row.append(noisy(rnd, (121, 85, 58), 12))
            elif kind == 3:
                v = noisy(rnd, (128, 128, 132), 16)
                row.append(v)
            elif kind == 4:
                row.append(noisy(rnd, (222, 205, 142), 10))
            else:
                row.append((255, 0, 255))
        px.append(row)
    return px


def main():
    rnd = random.Random(3)
    size = TILE * GRID
    img = [[(255, 0, 255)] * size for _ in range(size)]
    for t in range(GRID * GRID):
        kind = t if t <= 4 else 99
        pix = tile(kind, rnd)
        ox = (t % GRID) * TILE
        oy = (t // GRID) * TILE
        for y in range(TILE):
            for x in range(TILE):
                img[oy + y][ox + x] = pix[y][x]
    raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in img)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)) \
        + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(OUT, 'wb').write(png)
    print('blocks.png', size, 'x', size)


if __name__ == '__main__':
    main()
