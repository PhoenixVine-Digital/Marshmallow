#!/usr/bin/env python3
"""Generates the block atlas assets/blocks.png: 8 by 4 tiles of 16 by 16 pixels, three tiles for each of ten blocks (top, side, bottom, in that order),
so the tile of block b (1 to 10) on a top face is (b - 1) * 3, on a side face + 1, on a bottom face + 2. The look is paper and ink: soft pastel fills with a thin
violet-black outline round every tile, so the blocks read like inked stickers.

Blocks: 1 grass, 2 dirt, 3 stone, 4 brassite (mustard crystals), 5 resonite (teal crystals), 6 chimeite (pink crystals), 7 sand, 8 snow, 9 wood, 10 leaves, 11 water (one tile, number 30, used on every face).

    python tools/make_blocks.py

Replace it with your own pixel art of the same layout and the game uses it as is."""
import os, random, struct, zlib

TILE = 16
COLS = 8
ROWS = 4  # 32 tiles, 30 of them used
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'blocks.png')
INK = (39, 29, 52)

MINT = (150, 222, 176)
PEACH = (222, 178, 148)
LAVENDER = (194, 184, 214)
ORES = {4: (244, 192, 59), 5: (84, 190, 200), 6: (238, 140, 190)}
SAND = (240, 222, 168)
SNOW = (236, 240, 250)
BARK = (176, 132, 112)
RING = (222, 188, 150)
LEAF = (126, 200, 130)
WATER = (118, 178, 226)


def speckle(rnd, base, spread):
    return tuple(max(0, min(255, c + rnd.randint(-spread, spread))) for c in base)


def make_tile(block, kind, rnd):
    """kind 0 top, 1 side, 2 bottom"""
    px = [[None] * TILE for _ in range(TILE)]
    for y in range(TILE):
        for x in range(TILE):
            if block == 1:
                if kind == 0:
                    c = speckle(rnd, MINT, 10)
                elif kind == 1:
                    c = speckle(rnd, MINT, 10) if y < 5 else speckle(rnd, PEACH, 9)
                else:
                    c = speckle(rnd, PEACH, 9)
            elif block == 2:
                c = speckle(rnd, PEACH, 11)
            elif block == 3:
                c = speckle(rnd, LAVENDER, 8)
                # a couple of pale cracks
                if (x + y * 3) % 11 == 0 and 3 < x < 13 and 3 < y < 13:
                    c = tuple(v - 22 for v in c)
            elif block == 7:
                c = speckle(rnd, SAND, 7)
            elif block == 8:
                c = speckle(rnd, SNOW, 5) if kind == 0 or y < 6 else speckle(rnd, PEACH, 9)
            elif block == 9:
                if kind == 1:
                    c = speckle(rnd, BARK, 8)
                    if x % 4 == 1:
                        c = tuple(v - 24 for v in c)
                else:
                    c = speckle(rnd, RING, 8)
                    if (x - 8) ** 2 + (y - 8) ** 2 in (9, 10, 16, 17, 25, 26):
                        c = tuple(v - 26 for v in c)
            elif block == 11:
                c = speckle(rnd, WATER, 8)
                if (y + (x // 4) * 3) % 6 == 0 and x % 4 != 3:
                    c = tuple(min(255, v + 26) for v in c)
            elif block == 10:
                c = speckle(rnd, LEAF, 14)
                if (x * 3 + y * 5) % 7 == 0:
                    c = tuple(v - 28 for v in c)
            else:
                c = speckle(rnd, LAVENDER, 8)
            px[y][x] = c
    if 4 <= block <= 6:
        # crystals: a few small diamonds of the ore's colour with a pale highlight
        ore = ORES[block]
        for _ in range(4):
            cx = rnd.randint(3, 12)
            cy = rnd.randint(3, 12)
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    if abs(dx) + abs(dy) <= 2:
                        px[cy + dy][cx + dx] = speckle(rnd, ore, 8)
            px[cy - 1][cx - 1] = (255, 250, 235)
    # the ink outline (corners cut a pixel so tiles look slightly rounded)
    for i in range(TILE):
        for (x, y) in ((i, 0), (i, TILE - 1), (0, i), (TILE - 1, i)):
            px[y][x] = INK
    for (x, y) in ((1, 1), (TILE - 2, 1), (1, TILE - 2), (TILE - 2, TILE - 2)):
        px[y][x] = tuple((a + b) // 2 for a, b in zip(px[y][x], INK))
    return px


def main():
    rnd = random.Random(5)
    width = TILE * COLS
    height = TILE * ROWS
    img = [[(255, 0, 255)] * width for _ in range(height)]
    for block in range(1, 12):
        for kind in range(1 if block == 11 else 3):
            t = (block - 1) * 3 + kind
            ox = (t % COLS) * TILE
            oy = (t // COLS) * TILE
            tile = make_tile(block, kind, rnd)
            for y in range(TILE):
                for x in range(TILE):
                    img[oy + y][ox + x] = tile[y][x]
    raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in img)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) \
        + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')
    open(OUT, 'wb').write(png)
    print('blocks.png', width, 'x', height)


if __name__ == '__main__':
    main()
