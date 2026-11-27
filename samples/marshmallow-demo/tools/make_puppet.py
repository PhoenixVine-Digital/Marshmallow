#!/usr/bin/env python3
"""Writes a simple rigged character into ../assets/models/puppet.glb for the stdlib `model` topic: a blocky puppet on seven joints (hips, spine, head, two
arms, two legs), four coloured materials, and seven animations: "idle" (a slow breath, arms swaying), "walk" (legs and arms swinging, a bob), "run" (a quicker, wider stride), "jump" (the pose in the air), and three for the right arm, made to be layers: "wave", "dig" (a pick stroke, looping) and "place" (a reach forward, once). Standard
library only.

    python tools/make_puppet.py"""
import json, math, os, struct

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models')

# the length of the legs (a person's are close to half their height: this puppet's were 0.8 of 1.98, which at game speeds made the legs cycle too fast)
LEG = 0.95
# joints: name, parent, position in the rest pose (in the model's space)
# The legs have a knee and an ankle: thigh and shin are separate bones, so inverse kinematics can bend them to reach the ground. The two ankle nodes (the last
# two) are not in the skin: they are only marks of where a foot is, for the kinematics.
KNEE = LEG / 2
ANKLE = 0.05
JOINTS = [('hips', -1, (0.0, LEG, 0.0)), ('spine', 0, (0.0, LEG, 0.0)), ('head', 1, (0.0, LEG + 0.7, 0.0)), ('arm left', 1, (-0.4, LEG + 0.6, 0.0)),
          ('arm right', 1, (0.4, LEG + 0.6, 0.0)), ('leg left', 0, (-0.15, LEG, 0.0)), ('leg right', 0, (0.15, LEG, 0.0)),
          ('knee left', 5, (-0.15, KNEE, 0.0)), ('knee right', 6, (0.15, KNEE, 0.0)),
          ('ankle left', 7, (-0.15, ANKLE, 0.0)), ('ankle right', 8, (0.15, ANKLE, 0.0))]
HIPS, SPINE, HEAD, ARM_L, ARM_R, LEG_L, LEG_R, KNEE_L, KNEE_R, ANKLE_L, ANKLE_R = range(11)
SKINNED = 9   # the joints that move the mesh: the first nine

# body parts: material, joint, centre, size
SKIN, SHIRT, PANTS, INK = range(4)
PARTS = [
    (SKIN, HEAD, (0.0, LEG + 0.9, 0.0), (0.4, 0.4, 0.4)), (SKIN, HEAD, (0.0, LEG + 0.87, 0.22), (0.1, 0.1, 0.1)),
    (INK, HEAD, (0.0, LEG + 1.14, 0.0), (0.44, 0.1, 0.44)), (INK, HEAD, (-0.09, LEG + 0.94, 0.205), (0.06, 0.06, 0.02)), (INK, HEAD, (0.09, LEG + 0.94, 0.205), (0.06, 0.06, 0.02)),
    (SHIRT, SPINE, (0.0, LEG + 0.35, 0.0), (0.6, 0.7, 0.3)),
    (SHIRT, ARM_L, (-0.4, LEG + 0.275, 0.0), (0.18, 0.65, 0.2)), (SHIRT, ARM_R, (0.4, LEG + 0.275, 0.0), (0.18, 0.65, 0.2)),
    (SKIN, ARM_L, (-0.4, LEG - 0.08, 0.0), (0.16, 0.12, 0.18)), (SKIN, ARM_R, (0.4, LEG - 0.08, 0.0), (0.16, 0.12, 0.18)),
    # thighs hang on the hip joints, shins and feet on the knees
    (PANTS, LEG_L, (-0.15, (LEG + KNEE) / 2, 0.0), (0.22, LEG - KNEE, 0.24)), (PANTS, LEG_R, (0.15, (LEG + KNEE) / 2, 0.0), (0.22, LEG - KNEE, 0.24)),
    (PANTS, KNEE_L, (-0.15, (KNEE + 0.1) / 2, 0.0), (0.2, KNEE - 0.1, 0.22)), (PANTS, KNEE_R, (0.15, (KNEE + 0.1) / 2, 0.0), (0.2, KNEE - 0.1, 0.22)),
    (INK, KNEE_L, (-0.15, ANKLE, 0.07), (0.2, 0.1, 0.34)), (INK, KNEE_R, (0.15, ANKLE, 0.07), (0.2, 0.1, 0.34)),
]
COLORS = {SKIN: [0.95, 0.78, 0.64, 1.0], SHIRT: [0.49, 0.34, 0.75, 1.0], PANTS: [0.30, 0.38, 0.50, 1.0], INK: [0.15, 0.11, 0.20, 1.0]}
NAMES = {SKIN: 'skin', SHIRT: 'shirt', PANTS: 'pants', INK: 'ink'}


class Blob:
    def __init__(self):
        self.data = bytearray()
        self.views, self.accessors = [], []

    def acc(self, data, comp, count, kind, extra=None, target=None):
        while len(self.data) % 4:
            self.data.append(0)
        v = {'buffer': 0, 'byteOffset': len(self.data), 'byteLength': len(data)}
        if target:
            v['target'] = target
        self.views.append(v)
        self.data.extend(data)
        a = {'bufferView': len(self.views) - 1, 'componentType': comp, 'count': count, 'type': kind}
        a.update(extra or {})
        self.accessors.append(a)
        return len(self.accessors) - 1


def box(centre, size, joint, base):
    faces = [((0, 1, 0), [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)]), ((0, -1, 0), [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]),
             ((1, 0, 0), [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)]), ((-1, 0, 0), [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)]),
             ((0, 0, 1), [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]), ((0, 0, -1), [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)])]
    pos, nrm, joints, idx = [], [], [], []
    for n, corners in faces:
        first = base + len(pos)
        for x, y, z in corners:
            pos.append((centre[0] + x * size[0] / 2, centre[1] + y * size[1] / 2, centre[2] + z * size[2] / 2))
            nrm.append(n)
            joints.append(joint)
        idx += [first, first + 1, first + 2, first, first + 2, first + 3]
    return pos, nrm, joints, idx


def quat_x(deg):
    a = math.radians(deg) / 2
    return [math.sin(a), 0.0, 0.0, math.cos(a)]


def quat_z(deg):
    a = math.radians(deg) / 2
    return [0.0, 0.0, math.sin(a), math.cos(a)]


def main():
    b = Blob()
    prims = []
    for material in (SKIN, SHIRT, PANTS, INK):
        pos, nrm, joints, idx = [], [], [], []
        for m, joint, centre, size in PARTS:
            if m != material:
                continue
            p, n, j, i = box(centre, size, joint, len(pos))
            pos += p; nrm += n; joints += j; idx += i
        lo = [min(p[k] for p in pos) for k in range(3)]
        hi = [max(p[k] for p in pos) for k in range(3)]
        a_pos = b.acc(b''.join(struct.pack('<3f', *p) for p in pos), 5126, len(pos), 'VEC3', {'min': lo, 'max': hi}, 34962)
        a_nrm = b.acc(b''.join(struct.pack('<3f', *p) for p in nrm), 5126, len(nrm), 'VEC3', None, 34962)
        a_jnt = b.acc(b''.join(struct.pack('<4B', j, 0, 0, 0) for j in joints), 5121, len(joints), 'VEC4', None, 34962)
        a_wgt = b.acc(b''.join(struct.pack('<4f', 1.0, 0.0, 0.0, 0.0) for _ in joints), 5126, len(joints), 'VEC4', None, 34962)
        a_idx = b.acc(struct.pack('<%dH' % len(idx), *idx), 5123, len(idx), 'SCALAR', None, 34963)
        prims.append({'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'JOINTS_0': a_jnt, 'WEIGHTS_0': a_wgt}, 'indices': a_idx, 'material': material})
    # the matrices that undo the rest shape: a joint at p moves everything by -p (column by column)
    ibm = b''.join(struct.pack('<16f', 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, -p[0], -p[1], -p[2], 1) for _, _, p in JOINTS[:SKINNED])
    a_ibm = b.acc(ibm, 5126, SKINNED, 'MAT4')

    nodes = []
    for name, parent, p in JOINTS:
        pp = JOINTS[parent][2] if parent >= 0 else (0.0, 0.0, 0.0)
        nodes.append({'name': name, 'translation': [p[0] - pp[0], p[1] - pp[1], p[2] - pp[2]]})
    for i, (name, parent, p) in enumerate(JOINTS):
        if parent >= 0:
            nodes[parent].setdefault('children', []).append(i)
    nodes.append({'name': 'puppet', 'mesh': 0, 'skin': 0})
    mesh_node = len(nodes) - 1

    samplers, channels = [], []

    def track(node, path, times, values, kind):
        t = b.acc(struct.pack('<%df' % len(times), *times), 5126, len(times), 'SCALAR', {'min': [min(times)], 'max': [max(times)]})
        fmt = '<4f' if kind == 'VEC4' else '<3f'
        o = b.acc(b''.join(struct.pack(fmt, *v) for v in values), 5126, len(values), kind)
        samplers.append({'input': t, 'output': o, 'interpolation': 'LINEAR'})
        channels.append({'sampler': len(samplers) - 1, 'target': {'node': node, 'path': path}})

    animations = []
    # walk: one stride a second
    samplers, channels = [], []
    t5 = [0.0, 0.25, 0.5, 0.75, 1.0]
    swing = [45, 0, -45, 0, 45]
    track(LEG_L, 'rotation', t5, [quat_x(a) for a in swing], 'VEC4')
    track(LEG_R, 'rotation', t5, [quat_x(-a) for a in swing], 'VEC4')
    track(KNEE_L, 'rotation', t5, [quat_x(a) for a in (0, 62, 0, 0, 0)], 'VEC4')
    track(KNEE_R, 'rotation', t5, [quat_x(a) for a in (0, 0, 0, 62, 0)], 'VEC4')
    track(ARM_L, 'rotation', t5, [quat_x(-a * 0.9) for a in swing], 'VEC4')
    track(ARM_R, 'rotation', t5, [quat_x(a * 0.9) for a in swing], 'VEC4')
    track(HIPS, 'translation', t5, [(0.0, LEG + h, 0.0) for h in (0.0, 0.05, 0.0, 0.05, 0.0)], 'VEC3')
    track(SPINE, 'rotation', t5, [quat_x(a) for a in (4, 4, 4, 4, 4)], 'VEC4')
    # the stride: the legs are LEG - ANKLE long (hip to ankle) and swing 45 degrees each way (65 for the run) in four quarter-cycles, so a foot moves back through the stance at 4 * LEG * 45 degrees a
    # loop: that distance (in the model's units) is what a loop covers when the feet stay planted
    animations.append({'name': 'walk', 'samplers': samplers, 'channels': channels, 'extras': {'stride': round(4 * (LEG - ANKLE) * math.radians(45), 4)}})
    # run: a quicker, wider stride, 0.6 seconds, leaning forward
    samplers, channels = [], []
    tr = [0.0, 0.15, 0.3, 0.45, 0.6]
    swing = [65, 0, -65, 0, 65]
    track(LEG_L, 'rotation', tr, [quat_x(a) for a in swing], 'VEC4')
    track(LEG_R, 'rotation', tr, [quat_x(-a) for a in swing], 'VEC4')
    track(KNEE_L, 'rotation', tr, [quat_x(a) for a in (0, 85, 0, 0, 0)], 'VEC4')
    track(KNEE_R, 'rotation', tr, [quat_x(a) for a in (0, 0, 0, 85, 0)], 'VEC4')
    track(ARM_L, 'rotation', tr, [quat_x(-a * 1.1) for a in swing], 'VEC4')
    track(ARM_R, 'rotation', tr, [quat_x(a * 1.1) for a in swing], 'VEC4')
    track(HIPS, 'translation', tr, [(0.0, LEG + h, 0.0) for h in (0.0, 0.09, 0.0, 0.09, 0.0)], 'VEC3')
    track(SPINE, 'rotation', tr, [quat_x(a) for a in (14, 14, 14, 14, 14)], 'VEC4')
    animations.append({'name': 'run', 'samplers': samplers, 'channels': channels, 'extras': {'stride': round(4 * (LEG - ANKLE) * math.radians(65), 4)}})
    # jump: the pose in the air, arms thrown up and legs apart, a little flutter, looping over 0.8 seconds
    samplers, channels = [], []
    tj = [0.0, 0.4, 0.8]
    track(LEG_L, 'rotation', tj, [quat_x(a) for a in (28, 14, 28)], 'VEC4')
    track(LEG_R, 'rotation', tj, [quat_x(a) for a in (-22, -10, -22)], 'VEC4')
    track(KNEE_L, 'rotation', tj, [quat_x(a) for a in (35, 55, 35)], 'VEC4')
    track(KNEE_R, 'rotation', tj, [quat_x(a) for a in (50, 30, 50)], 'VEC4')
    track(ARM_L, 'rotation', tj, [quat_z(-a) for a in (125, 140, 125)], 'VEC4')
    track(ARM_R, 'rotation', tj, [quat_z(a) for a in (125, 140, 125)], 'VEC4')
    track(HIPS, 'translation', tj, [(0.0, LEG, 0.0), (0.0, LEG + 0.03, 0.0), (0.0, LEG, 0.0)], 'VEC3')
    track(SPINE, 'rotation', tj, [quat_x(a) for a in (-6, -10, -6)], 'VEC4')
    animations.append({'name': 'jump', 'samplers': samplers, 'channels': channels})
    # dig: the right arm swings forward and down over and over, a pick stroke every half second (made to be a layer on the arm)
    samplers, channels = [], []
    td = [0.0, 0.25, 0.5]
    track(ARM_R, 'rotation', td, [quat_x(a) for a in (-35, -125, -35)], 'VEC4')
    animations.append({'name': 'dig', 'samplers': samplers, 'channels': channels})
    # place: the right arm reaches forward, holds a beat, and comes back, once, over 0.5 seconds (a layer on the arm)
    samplers, channels = [], []
    tp = [0.0, 0.14, 0.32, 0.5]
    track(ARM_R, 'rotation', tp, [quat_x(a) for a in (0, -92, -92, 0)], 'VEC4')
    animations.append({'name': 'place', 'samplers': samplers, 'channels': channels})
    # wave: the right arm goes up and waves, and the body leans a little into it (the lean is only for the whole-body use: used as a layer on the arm, the
    # mask leaves it out)
    samplers, channels = [], []
    tw = [0.0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8, 2.1]
    track(ARM_R, 'rotation', tw, [quat_z(a) for a in (0, 150, 128, 172, 128, 172, 150, 0)], 'VEC4')
    track(SPINE, 'rotation', tw, [quat_z(a) for a in (0, 6, 6, 6, 6, 6, 6, 0)], 'VEC4')
    animations.append({'name': 'wave', 'samplers': samplers, 'channels': channels})
    # idle: a breath and loose arms over two seconds
    samplers, channels = [], []
    t3 = [0.0, 1.0, 2.0]
    track(HIPS, 'translation', t3, [(0.0, LEG, 0.0), (0.0, LEG + 0.015, 0.0), (0.0, LEG, 0.0)], 'VEC3')
    track(ARM_L, 'rotation', t3, [quat_z(a) for a in (4, 9, 4)], 'VEC4')
    track(ARM_R, 'rotation', t3, [quat_z(a) for a in (-4, -9, -4)], 'VEC4')
    track(HEAD, 'rotation', t3, [quat_z(a) for a in (0, 3, 0)], 'VEC4')
    animations.append({'name': 'idle', 'samplers': samplers, 'channels': channels})

    doc = {
        'asset': {'version': '2.0', 'generator': 'make_puppet.py'},
        'scene': 0, 'scenes': [{'nodes': [0, mesh_node]}],
        'nodes': nodes, 'meshes': [{'name': 'puppet', 'primitives': prims}],
        'materials': [{'name': NAMES[k], 'pbrMetallicRoughness': {'baseColorFactor': COLORS[k]}} for k in (SKIN, SHIRT, PANTS, INK)],
        'skins': [{'joints': list(range(SKINNED)), 'inverseBindMatrices': a_ibm, 'skeleton': 0}],
        'animations': animations,
        'accessors': b.accessors, 'bufferViews': b.views, 'buffers': [{'byteLength': len(b.data)}],
    }
    text = json.dumps(doc, separators=(',', ':')).encode()
    while len(text) % 4:
        text += b' '
    blob = bytes(b.data)
    total = 12 + 8 + len(text) + 8 + len(blob)
    glb = struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(blob), b'BIN\x00') + blob
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'puppet.glb'), 'wb') as f:
        f.write(glb)
    print('puppet.glb', len(glb), 'bytes')


main()
