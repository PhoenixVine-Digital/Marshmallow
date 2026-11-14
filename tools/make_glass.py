#!/usr/bin/env python3
"""Writes assets/models/glass.glb: a solid orange cube behind three see-through panes (blue, pink, green: glTF alphaMode BLEND, opacity 0.45),
listed in the file nearest-first, so a viewer that does not sort the see-through parts farthest-first gets the colours in the wrong order.
Standard library only."""
import json, os, struct

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models', 'glass.glb')


def box(hx, hy, hz):
    faces = [((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]), ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
             ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]), ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
             ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]), ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)])]
    pos, nrm, uv, idx = [], [], [], []
    for n, corners in faces:
        base = len(pos)
        for (x, y, z), (u, v) in zip(corners, ((0, 1), (1, 1), (1, 0), (0, 0))):
            pos.append((x * hx, y * hy, z * hz))
            nrm.append(n)
            uv.append((u, v))
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    return pos, nrm, uv, idx


def main():
    # (name, half sizes, translation along z, colour, opacity): the middle of the scene is z 0 and the camera looks from +z
    things = [
        ('pane green', (0.9, 0.9, 0.03), (0.35, 0.0, 0.9), (0.25, 0.85, 0.45), 0.45),
        ('pane pink', (0.9, 0.9, 0.03), (0.0, 0.0, 0.5), (0.95, 0.35, 0.65), 0.45),
        ('pane blue', (0.9, 0.9, 0.03), (-0.35, 0.0, 0.1), (0.3, 0.5, 0.95), 0.45),
        ('cube', (0.45, 0.45, 0.45), (0.0, 0.0, -0.6), (0.96, 0.62, 0.2), 1.0),
    ]
    blob = bytearray()
    views, accessors, meshes, materials, nodes = [], [], [], [], []

    def add(data, fmt, target, kind, count, ctype, extra=None):
        while len(blob) % 4:
            blob.append(0)
        views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data), 'target': target})
        blob.extend(data)
        a = {'bufferView': len(views) - 1, 'componentType': ctype, 'count': count, 'type': kind}
        if extra:
            a.update(extra)
        accessors.append(a)
        return len(accessors) - 1

    for i, (name, half, at, col, alpha) in enumerate(things):
        pos, nrm, uv, idx = box(*half)
        lo = [min(p[k] for p in pos) for k in range(3)]
        hi = [max(p[k] for p in pos) for k in range(3)]
        a_pos = add(b''.join(struct.pack('<3f', *p) for p in pos), 'f', 34962, 'VEC3', len(pos), 5126, {'min': lo, 'max': hi})
        a_nrm = add(b''.join(struct.pack('<3f', *n) for n in nrm), 'f', 34962, 'VEC3', len(nrm), 5126)
        a_uv = add(b''.join(struct.pack('<2f', *t) for t in uv), 'f', 34962, 'VEC2', len(uv), 5126)
        a_idx = add(b''.join(struct.pack('<H', k) for k in idx), 'H', 34963, 'SCALAR', len(idx), 5123)
        mat = {'name': name, 'pbrMetallicRoughness': {'baseColorFactor': [col[0], col[1], col[2], alpha], 'metallicFactor': 0, 'roughnessFactor': 1}}
        if alpha < 1:
            mat['alphaMode'] = 'BLEND'
        materials.append(mat)
        meshes.append({'primitives': [{'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'TEXCOORD_0': a_uv}, 'indices': a_idx, 'material': i}]})
        nodes.append({'name': name, 'mesh': i, 'translation': list(at)})
    doc = {'asset': {'version': '2.0', 'generator': 'make_glass.py'}, 'scene': 0, 'scenes': [{'nodes': list(range(len(nodes)))}], 'nodes': nodes,
           'meshes': meshes, 'materials': materials, 'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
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
