#!/usr/bin/env python3
"""Writes sample Wavefront OBJ models into ../assets/models (the stdlib `model` topic loads them):

    crystal.obj   a faceted crystal (flat normals, hard edges)
    vase.obj      a turned vase (smooth normals, texture coordinates)
    tree.obj      a trunk and three stacked cones of leaves

Any OBJ from a modelling tool works the same way. Standard library only."""
import math, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models')


def write(name, lines):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name), 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(name)


def crystal():
    """a hexagonal prism with pointed ends: faces only, the loader works out flat normals"""
    n = 6
    v, f = [], []
    r, h, tip = 0.5, 1.0, 0.7
    v.append((0, -tip, 0))          # 1 bottom tip
    v.append((0, h + tip, 0))       # 2 top tip
    for i in range(n):
        a = 2 * math.pi * i / n
        v.append((r * math.cos(a), 0.0, r * math.sin(a)))      # ring at the bottom, from 3
    for i in range(n):
        a = 2 * math.pi * i / n
        v.append((r * math.cos(a), h, r * math.sin(a)))        # ring at the top, from 3 + n
    for i in range(n):
        j = (i + 1) % n
        b0, b1, t0, t1 = 3 + i, 3 + j, 3 + n + i, 3 + n + j
        f.append((b0, t0, t1, b1))         # side
        f.append((1, b1, b0))              # bottom point
        f.append((2, t0, t1))              # top point
    lines = ['# crystal']
    lines += ['v %.5f %.5f %.5f' % p for p in v]
    for face in f:
        lines.append('f ' + ' '.join(str(i) for i in face))
    write('crystal.obj', lines)


def lathe(profile, segments, smooth=True):
    """a surface of revolution from a profile of (radius, height) points, with normals and texture coordinates"""
    v, vt, vn, f = [], [], [], []
    rows = len(profile)
    for ri, (r, y) in enumerate(profile):
        # the slope of the profile here, for the normal
        r0, y0 = profile[max(ri - 1, 0)]
        r1, y1 = profile[min(ri + 1, rows - 1)]
        dr, dy = r1 - r0, y1 - y0
        ln = math.hypot(dr, dy) or 1.0
        nr, ny = dy / ln, -dr / ln
        for si in range(segments + 1):
            a = 2 * math.pi * si / segments
            v.append((r * math.cos(a), y, r * math.sin(a)))
            vt.append((si / segments, ri / (rows - 1)))
            vn.append((nr * math.cos(a), ny, nr * math.sin(a)))
    for ri in range(rows - 1):
        for si in range(segments):
            a = ri * (segments + 1) + si + 1
            b = a + 1
            c = a + segments + 1
            d = c + 1
            f.append((a, c, d, b))
    lines = ['# lathe']
    lines += ['v %.5f %.5f %.5f' % p for p in v]
    lines += ['vt %.5f %.5f' % p for p in vt]
    lines += ['vn %.5f %.5f %.5f' % p for p in vn]
    for face in f:
        lines.append('f ' + ' '.join('%d/%d/%d' % (i, i, i) for i in face))
    return lines


def vase():
    profile = []
    for i in range(0, 31):
        t = i / 30
        r = 0.25 + 0.25 * math.sin(math.pi * (0.1 + 0.9 * t) ** 1.2) + (0.0 if t < 0.85 else 0.08 * (t - 0.85) / 0.15)
        profile.append((r, t * 1.6))
    profile.insert(0, (0.0, 0.0))
    write('vase.obj', lathe(profile, 28))


def tree():
    lines = ['# tree']
    v, f = [], []

    def cone(cx, y0, y1, r, n=10):
        base = len(v) + 1
        v.append((cx, y1, 0))
        for i in range(n):
            a = 2 * math.pi * i / n
            v.append((cx + r * math.cos(a), y0, r * math.sin(a)))
        v.append((cx, y0, 0))
        for i in range(n):
            j = (i + 1) % n
            f.append((base, base + 1 + j, base + 1 + i))                 # the side, facing out
            f.append((base + n + 1, base + 1 + i, base + 1 + j))        # the underside

    # a trunk: a square column
    s = 0.12
    t0 = len(v) + 1
    for y in (0.0, 0.7):
        for x, z in ((-s, -s), (s, -s), (s, s), (-s, s)):
            v.append((x, y, z))
    for i in range(4):
        j = (i + 1) % 4
        f.append((t0 + i, t0 + j, t0 + 4 + j, t0 + 4 + i))
    cone(0, 0.5, 1.5, 0.6)
    cone(0, 1.1, 2.0, 0.48)
    cone(0, 1.65, 2.5, 0.34)
    lines += ['v %.5f %.5f %.5f' % p for p in v]
    for face in f:
        lines.append('f ' + ' '.join(str(i) for i in face))
    write('tree.obj', lines)


crystal()
vase()
tree()
