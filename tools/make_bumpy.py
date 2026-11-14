#!/usr/bin/env python3
"""Writes assets/models/bumpy.glb: a cube with a plain stone-grey colour and a normal map of round domes (four to a face side), as glTF `normalTexture`.
With the engine's light the domes look raised: lit on the side facing the light, dark on the other. Standard library only."""
import json, math, os, struct, zlib

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models', 'bumpy.glb')


def png(pixels):
    h, w = len(pixels), len(pixels[0])
    raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in pixels)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


def dome_normals(size=128, cells=2):
    """a normal map: a dome in every cell. Red is +x (right), green is +y (UP the picture, as glTF has it), blue is out of the surface."""
    rows = []
    cell = size // cells
    for y in range(size):
        row = []
        for x in range(size):
            u = ((x % cell) + 0.5) / cell * 2 - 1
            v = ((y % cell) + 0.5) / cell * 2 - 1
            r2 = u * u + v * v
            if r2 < 0.8:
                nz = math.sqrt(1 - r2 * 0.8)
                n = (u * 0.9, -v * 0.9, nz)   # image y runs down, so up is -v
            else:
                n = (0.0, 0.0, 1.0)
            l = math.sqrt(sum(c * c for c in n))
            row.append(tuple(int((c / l * 0.5 + 0.5) * 255 + 0.5) for c in n))
        rows.append(row)
    return png(rows)


def box():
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


def main():
    pos, nrm, uv, idx = box()
    blob = bytearray()
    views, accessors = [], []

    def add(data, target, kind, count, ctype, extra=None):
        while len(blob) % 4:
            blob.append(0)
        v = {'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)}
        if target:
            v['target'] = target
        views.append(v)
        blob.extend(data)
        if kind:
            a = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': count, 'type': kind}
            if extra:
                a.update(extra)
            accessors.append(a)
            return len(accessors) - 1
        return len(views) - 1

    lo = [min(p[k] for p in pos) for k in range(3)]
    hi = [max(p[k] for p in pos) for k in range(3)]
    a_pos = add(b''.join(struct.pack('<3f', *p) for p in pos), 34962, 'VEC3', len(pos), 5126, {'min': lo, 'max': hi})
    a_nrm = add(b''.join(struct.pack('<3f', *n) for n in nrm), 34962, 'VEC3', len(nrm), 5126)
    a_uv = add(b''.join(struct.pack('<2f', *t) for t in uv), 34962, 'VEC2', len(uv), 5126)
    a_idx = add(b''.join(struct.pack('<H', k) for k in idx), 34963, 'SCALAR', len(idx), 5123)
    image_view = add(dome_normals(), None, None, 0, 0)
    doc = {'asset': {'version': '2.0', 'generator': 'make_bumpy.py'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'bumpy', 'mesh': 0}],
           'meshes': [{'primitives': [{'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'TEXCOORD_0': a_uv}, 'indices': a_idx, 'material': 0}]}],
           'materials': [{'name': 'domes', 'pbrMetallicRoughness': {'baseColorFactor': [0.78, 0.74, 0.7, 1], 'metallicFactor': 0, 'roughnessFactor': 1},
                          'normalTexture': {'index': 0, 'scale': 1.0}}],
           'textures': [{'source': 0}], 'images': [{'bufferView': image_view, 'mimeType': 'image/png'}],
           'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
    js = json.dumps(doc).encode()
    while len(js) % 4:
        js += b' '
    while len(blob) % 4:
        blob.append(0)
    glb = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    open(OUT, 'wb').write(glb)
    print('wrote', os.path.normpath(OUT), len(glb), 'bytes')


main()
