#!/usr/bin/env python3
"""Writes two animated glTF models into ../assets/models for the stdlib `model` topic:

    windmill.gltf (+ windmill.bin)   a tower and a hub with two blades: the hub node turns round (a node animation: parts that hang on moving nodes)
    tentacle.glb                     a four-sided column on three joints (a skin): two of the joints sway, and the column bends with them

Standard library only."""
import json, math, os, struct

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models')


class Blob:
    def __init__(self):
        self.data = bytearray()
        self.views, self.accessors = [], []

    def view(self, data, target=None):
        while len(self.data) % 4:
            self.data.append(0)
        v = {'buffer': 0, 'byteOffset': len(self.data), 'byteLength': len(data)}
        if target:
            v['target'] = target
        self.views.append(v)
        self.data.extend(data)
        return len(self.views) - 1

    def acc(self, data, comp, count, kind, extra=None, target=None):
        a = {'bufferView': self.view(data, target), 'componentType': comp, 'count': count, 'type': kind}
        a.update(extra or {})
        self.accessors.append(a)
        return len(self.accessors) - 1


def box_geometry():
    faces = [((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]), ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
             ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]), ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
             ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]), ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)])]
    pos, nrm, uv, idx = [], [], [], []
    for n, corners in faces:
        base = len(pos)
        for (x, y, z), (u, v) in zip(corners, ((0, 1), (1, 1), (1, 0), (0, 0))):
            pos.append((x * 0.5, y * 0.5, z * 0.5)); nrm.append(n); uv.append((u, v))
        idx += [base, base + 1, base + 2, base, base + 2, base + 3]
    return pos, nrm, uv, idx


def pack(fmt, rows):
    return b''.join(struct.pack(fmt, *r) for r in rows)


def quat_z(deg):
    a = math.radians(deg) / 2
    return [0.0, 0.0, math.sin(a), math.cos(a)]


def windmill():
    b = Blob()
    pos, nrm, uv, idx = box_geometry()
    lo = [min(p[i] for p in pos) for i in range(3)]
    hi = [max(p[i] for p in pos) for i in range(3)]
    a_pos = b.acc(pack('<3f', pos), 5126, len(pos), 'VEC3', {'min': lo, 'max': hi}, 34962)
    a_nrm = b.acc(pack('<3f', nrm), 5126, len(nrm), 'VEC3', None, 34962)
    a_uv = b.acc(pack('<2f', uv), 5126, len(uv), 'VEC2', None, 34962)
    a_idx = b.acc(struct.pack('<%dH' % len(idx), *idx), 5123, len(idx), 'SCALAR', None, 34963)
    prim = lambda m: {'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'TEXCOORD_0': a_uv}, 'indices': a_idx, 'material': m}
    # the animation: the hub turns a full circle in four quarter turns, every 4 seconds
    times = [0.0, 1.0, 2.0, 3.0, 4.0]
    a_time = b.acc(struct.pack('<5f', *times), 5126, 5, 'SCALAR', {'min': [0.0], 'max': [4.0]})
    a_rot = b.acc(b''.join(struct.pack('<4f', *quat_z(-90 * i)) for i in range(5)), 5126, 5, 'VEC4')
    doc = {
        'asset': {'version': '2.0', 'generator': 'make_gltf_anim.py'},
        'scene': 0, 'scenes': [{'nodes': [0]}],
        'nodes': [
            {'name': 'windmill', 'children': [1, 2]},
            {'name': 'tower', 'mesh': 0, 'translation': [0.0, 1.0, 0.0], 'scale': [0.9, 2.0, 0.9]},
            {'name': 'hub', 'translation': [0.0, 2.2, 0.55], 'children': [3, 4, 5]},
            {'name': 'blade a', 'mesh': 1, 'scale': [0.18, 2.6, 0.06]},
            {'name': 'blade b', 'mesh': 1, 'scale': [2.6, 0.18, 0.06]},
            {'name': 'cap', 'mesh': 2, 'scale': [0.3, 0.3, 0.3], 'translation': [0.0, 0.0, 0.05]},
        ],
        'meshes': [{'primitives': [prim(0)]}, {'primitives': [prim(1)]}, {'primitives': [prim(2)]}],
        'materials': [{'pbrMetallicRoughness': {'baseColorFactor': [0.87, 0.78, 0.66, 1.0]}},
                      {'pbrMetallicRoughness': {'baseColorFactor': [0.95, 0.93, 0.88, 1.0]}},
                      {'pbrMetallicRoughness': {'baseColorFactor': [0.49, 0.34, 0.75, 1.0]}}],
        'animations': [{'name': 'turn', 'samplers': [{'input': a_time, 'output': a_rot, 'interpolation': 'LINEAR'}],
                        'channels': [{'sampler': 0, 'target': {'node': 2, 'path': 'rotation'}}]}],
        'accessors': b.accessors, 'bufferViews': b.views, 'buffers': [{'uri': 'windmill.bin', 'byteLength': len(b.data)}],
    }
    with open(os.path.join(OUT, 'windmill.gltf'), 'w') as f:
        json.dump(doc, f, indent=1)
    with open(os.path.join(OUT, 'windmill.bin'), 'wb') as f:
        f.write(bytes(b.data))
    print('windmill.gltf, windmill.bin')


def tentacle():
    b = Blob()
    # a four-sided column 3 high: rings every half unit
    rings = [i * 0.5 for i in range(7)]
    pos, nrm, uv, joints, weights, idx = [], [], [], [], [], []
    corners = [(-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3)]
    for ring, y in enumerate(rings):
        for k, (x, z) in enumerate(corners):
            pos.append((x, y, z))
            ln = math.hypot(x, z)
            nrm.append((x / ln, 0.0, z / ln))
            uv.append((k / 4.0, y / 3.0))
            if y <= 1.0:
                joints.append((0, 1, 0, 0)); weights.append((1 - y, y, 0.0, 0.0))
            elif y <= 2.0:
                joints.append((1, 2, 0, 0)); weights.append((2 - y, y - 1, 0.0, 0.0))
            else:
                joints.append((2, 0, 0, 0)); weights.append((1.0, 0.0, 0.0, 0.0))
    for ring in range(len(rings) - 1):
        for k in range(4):
            a = ring * 4 + k
            c = ring * 4 + (k + 1) % 4
            idx += [a, c, c + 4, a, c + 4, a + 4]
    a_pos = b.acc(pack('<3f', pos), 5126, len(pos), 'VEC3', {'min': [-0.3, 0.0, -0.3], 'max': [0.3, 3.0, 0.3]}, 34962)
    a_nrm = b.acc(pack('<3f', nrm), 5126, len(nrm), 'VEC3', None, 34962)
    a_uv = b.acc(pack('<2f', uv), 5126, len(uv), 'VEC2', None, 34962)
    a_joints = b.acc(pack('<4B', joints), 5121, len(joints), 'VEC4', None, 34962)
    a_weights = b.acc(pack('<4f', weights), 5126, len(weights), 'VEC4', None, 34962)
    a_idx = b.acc(struct.pack('<%dH' % len(idx), *idx), 5123, len(idx), 'SCALAR', None, 34963)
    # the matrices that undo the rest shape: joint k sits at height k, so they move everything down by k (column by column)
    ibm = b''.join(struct.pack('<16f', 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, -k, 0, 1) for k in range(3))
    a_ibm = b.acc(ibm, 5126, 3, 'MAT4')
    times = [0.0, 0.5, 1.0, 1.5, 2.0]
    a_time = b.acc(struct.pack('<5f', *times), 5126, 5, 'SCALAR', {'min': [0.0], 'max': [2.0]})
    sway = lambda amp: b.acc(b''.join(struct.pack('<4f', *quat_z(a)) for a in (0, amp, 0, -amp, 0)), 5126, 5, 'VEC4')
    a_r1 = sway(40)
    a_r2 = sway(55)
    doc = {
        'asset': {'version': '2.0', 'generator': 'make_gltf_anim.py'},
        'scene': 0, 'scenes': [{'nodes': [0, 3]}],
        'nodes': [
            {'name': 'joint 0', 'children': [1]},
            {'name': 'joint 1', 'translation': [0.0, 1.0, 0.0], 'children': [2]},
            {'name': 'joint 2', 'translation': [0.0, 1.0, 0.0]},
            {'name': 'body', 'mesh': 0, 'skin': 0},
        ],
        'meshes': [{'primitives': [{'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'TEXCOORD_0': a_uv, 'JOINTS_0': a_joints, 'WEIGHTS_0': a_weights}, 'indices': a_idx, 'material': 0}]}],
        'materials': [{'pbrMetallicRoughness': {'baseColorFactor': [0.30, 0.66, 0.72, 1.0]}}],
        'skins': [{'joints': [0, 1, 2], 'inverseBindMatrices': a_ibm, 'skeleton': 0}],
        'animations': [{'name': 'sway', 'samplers': [{'input': a_time, 'output': a_r1, 'interpolation': 'LINEAR'}, {'input': a_time, 'output': a_r2, 'interpolation': 'LINEAR'}],
                        'channels': [{'sampler': 0, 'target': {'node': 1, 'path': 'rotation'}}, {'sampler': 1, 'target': {'node': 2, 'path': 'rotation'}}]}],
        'accessors': b.accessors, 'bufferViews': b.views, 'buffers': [{'byteLength': len(b.data)}],
    }
    text = json.dumps(doc, separators=(',', ':')).encode()
    while len(text) % 4:
        text += b' '
    blob = bytes(b.data)
    total = 12 + 8 + len(text) + 8 + len(blob)
    glb = struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(blob), b'BIN\x00') + blob
    with open(os.path.join(OUT, 'tentacle.glb'), 'wb') as f:
        f.write(glb)
    print('tentacle.glb')


os.makedirs(OUT, exist_ok=True)
windmill()
tentacle()
