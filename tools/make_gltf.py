#!/usr/bin/env python3
"""Writes a sample glTF model into ../assets/models, in both forms the stdlib `model` topic reads:

    lantern.gltf (+ lantern.bin, lantern_panes.png)   JSON with a binary buffer and a picture beside it
    lantern.glb                                       the same, all in one file

A lantern: a base, a pole, a turned (rotated) glass box with a painted picture, and a glowing cap; nodes inside nodes, translation / rotation / scale,
three materials (two plain colours and one textured). Standard library only."""
import json, math, os, random, struct, zlib

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models')


def png(pixels):
    h, w = len(pixels), len(pixels[0])
    raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in pixels)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


def panes_picture():
    rnd = random.Random(9)
    ink = (39, 29, 52)
    rows = []
    for y in range(64):
        row = []
        for x in range(64):
            c = (250, 226, 150) if (x // 32 + y // 32) % 2 == 0 else (244, 192, 59)
            c = tuple(max(0, min(255, v + rnd.randint(-6, 6))) for v in c)
            if x % 32 < 2 or y % 32 < 2:
                c = ink
            row.append(c)
        rows.append(row)
    return png(rows)


def box():
    """a unit cube centred on the origin: positions, normals, texture coordinates, indices"""
    faces = [((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]), ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
             ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]), ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
             ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]), ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)])]
    pos, nrm, uv, idx = [], [], [], []
    for n, corners in faces:
        base = len(pos)
        for (x, y, z), (u, v) in zip(corners, ((0, 1), (1, 1), (1, 0), (0, 0))):
            pos.append((x * 0.5, y * 0.5, z * 0.5))
            nrm.append(n)
            uv.append((u, v))
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    return pos, nrm, uv, idx


def build(embed):
    pos, nrm, uv, idx = box()
    blob = bytearray()
    views, accessors = [], []

    def add_view(data, target=None):
        while len(blob) % 4:
            blob.append(0)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)})
        if target:
            views[-1]['target'] = target
        blob.extend(data)
        return len(views) - 1

    def add_acc(view, comp, count, kind, extra=None):
        a = {'bufferView': view, 'componentType': comp, 'count': count, 'type': kind}
        a.update(extra or {})
        accessors.append(a)
        return len(accessors) - 1

    lo = [min(p[i] for p in pos) for i in range(3)]
    hi = [max(p[i] for p in pos) for i in range(3)]
    a_pos = add_acc(add_view(b''.join(struct.pack('<3f', *p) for p in pos), 34962), 5126, len(pos), 'VEC3', {'min': lo, 'max': hi})
    a_nrm = add_acc(add_view(b''.join(struct.pack('<3f', *p) for p in nrm), 34962), 5126, len(nrm), 'VEC3')
    a_uv = add_acc(add_view(b''.join(struct.pack('<2f', *p) for p in uv), 34962), 5126, len(uv), 'VEC2')
    a_idx = add_acc(add_view(b''.join(struct.pack('<H', i) for i in idx), 34963), 5123, len(idx), 'SCALAR')
    picture = panes_picture()
    image = {}
    if embed:
        image = {'bufferView': add_view(picture), 'mimeType': 'image/png'}
    else:
        image = {'uri': 'lantern_panes.png'}

    prim = lambda mat: {'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'TEXCOORD_0': a_uv}, 'indices': a_idx, 'material': mat}
    half = math.sin(math.pi / 8)
    doc = {
        'asset': {'version': '2.0', 'generator': 'make_gltf.py'},
        'scene': 0, 'scenes': [{'nodes': [0]}],
        'nodes': [
            {'name': 'lantern', 'translation': [0.0, 0.0, 0.0], 'children': [1, 2, 3]},
            {'name': 'base', 'mesh': 0, 'translation': [0.0, 0.1, 0.0], 'scale': [0.8, 0.2, 0.8]},
            {'name': 'pole', 'mesh': 0, 'translation': [0.0, 0.9, 0.0], 'scale': [0.12, 1.6, 0.12]},
            {'name': 'lamp', 'translation': [0.0, 1.95, 0.0], 'rotation': [0.0, half, 0.0, math.cos(math.pi / 8)], 'children': [4, 5]},
            {'name': 'glass', 'mesh': 1, 'scale': [0.5, 0.5, 0.5]},
            {'name': 'cap', 'mesh': 2, 'translation': [0.0, 0.38, 0.0], 'scale': [0.62, 0.1, 0.62]},
        ],
        'meshes': [{'primitives': [prim(0)]}, {'primitives': [prim(1)]}, {'primitives': [prim(2)]}],
        'materials': [
            {'name': 'iron', 'pbrMetallicRoughness': {'baseColorFactor': [0.30, 0.24, 0.38, 1.0]}},
            {'name': 'glass', 'pbrMetallicRoughness': {'baseColorFactor': [1.0, 1.0, 1.0, 1.0], 'baseColorTexture': {'index': 0}}},
            {'name': 'cap', 'pbrMetallicRoughness': {'baseColorFactor': [0.85, 0.5, 0.78, 1.0]}},
        ],
        'textures': [{'source': 0}], 'images': [image],
        'accessors': accessors, 'bufferViews': views,
    }
    while len(blob) % 4:
        blob.append(0)
    return doc, bytes(blob), picture


def main():
    os.makedirs(OUT, exist_ok=True)
    doc, blob, picture = build(embed=False)
    doc['buffers'] = [{'uri': 'lantern.bin', 'byteLength': len(blob)}]
    with open(os.path.join(OUT, 'lantern.gltf'), 'w') as f:
        json.dump(doc, f, indent=1)
    with open(os.path.join(OUT, 'lantern.bin'), 'wb') as f:
        f.write(blob)
    with open(os.path.join(OUT, 'lantern_panes.png'), 'wb') as f:
        f.write(picture)
    print('lantern.gltf, lantern.bin, lantern_panes.png')

    doc, blob, _ = build(embed=True)
    doc['buffers'] = [{'byteLength': len(blob)}]
    text = json.dumps(doc, separators=(',', ':')).encode()
    while len(text) % 4:
        text += b' '
    total = 12 + 8 + len(text) + 8 + len(blob)
    glb = struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(blob), b'BIN\x00') + blob
    with open(os.path.join(OUT, 'lantern.glb'), 'wb') as f:
        f.write(glb)
    print('lantern.glb')


main()
