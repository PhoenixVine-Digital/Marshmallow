#!/usr/bin/env python3
"""Writes a small Blockbench model, assets/models/robot.bbmodel, for the stdlib `model` topic's Blockbench loader (a stand-in for a model drawn in Blockbench:
cubes with face pictures, groups that turn about their pivots, a texture stored inside the file). It follows the .bbmodel layout Blockbench saves for a "free"
model; open it in Blockbench to see it there. Standard library only.

    python tools/make_bbmodel.py"""
import base64, json, os, random, struct, uuid, zlib

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'models')
W = H = 32
INK = (39, 29, 52)


def png(pixels):
    h, w = len(pixels), len(pixels[0])
    raw = b''.join(b'\x00' + b''.join(bytes(p[:3]) + bytes([p[3] if len(p) > 3 else 255]) for p in row) for row in pixels)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


def texture():
    """32 by 32: a swatch of plain colour for each part, with a face on the head, in the paper-and-ink palette"""
    rnd = random.Random(7)
    px = [[(0, 0, 0, 0) for _ in range(W)] for _ in range(H)]
    swatches = {  # name: (x, y, size, colour)
        'torso': (0, 0, 8, (150, 120, 220)), 'legs': (8, 0, 8, (96, 118, 150)), 'arms': (16, 0, 8, (222, 178, 148)),
        'head': (0, 8, 8, (194, 184, 214)), 'face': (8, 8, 8, (194, 184, 214)), 'foot': (16, 8, 8, INK),
        'antenna': (24, 0, 8, (244, 192, 59)),
    }
    for name, (x0, y0, size, colour) in swatches.items():
        for y in range(size):
            for x in range(size):
                c = tuple(max(0, min(255, v + rnd.randint(-8, 8))) for v in colour)
                edge = x in (0, size - 1) or y in (0, size - 1)
                px[y0 + y][x0 + x] = (INK if edge else c) + (255,)
    # the face: two eyes and a mouth on the 'face' swatch
    for (x, y) in ((10, 11), (11, 11), (13, 11), (14, 11), (10, 12), (11, 12), (13, 12), (14, 12), (10, 14), (11, 14), (12, 14), (13, 14), (14, 14)):
        px[y][x] = INK + (255,)
    # a cut-out: part of the swatch for the antenna ball is see-through (alpha 0), to show cut-out pixels work
    for y in range(0, 2):
        for x in range(25, 31):
            px[y][x] = (0, 0, 0, 0)
    return png(px)


def uid():
    return str(uuid.uuid4())


def cube(name, frm, to, origin, region, face_region=None, rotation=None):
    """a cube whose six faces show the swatch `region` (x, y, size), except the front (north) which shows `face_region` when given"""
    x, y, s = region
    faces = {}
    for side in ('north', 'east', 'south', 'west', 'up', 'down'):
        r = face_region if (side == 'north' and face_region) else region
        faces[side] = {'uv': [r[0] + 1, r[1] + 1, r[0] + r[2] - 1, r[1] + r[2] - 1], 'texture': 0}
    e = {'name': name, 'box_uv': False, 'rescale': False, 'locked': False, 'light_emission': 0, 'render_order': 'default', 'allow_mirror_modeling': True,
         'from': frm, 'to': to, 'autouv': 0, 'color': 0, 'origin': origin, 'faces': faces, 'type': 'cube', 'uuid': uid()}
    if rotation:
        e['rotation'] = rotation
    return e


def group(name, origin, children, rotation=None):
    g = {'name': name, 'origin': origin, 'color': 0, 'uuid': uid(), 'export': True, 'mirror_uv': False, 'isOpen': True, 'locked': False, 'visibility': True,
         'autouv': 0, 'children': children}
    if rotation:
        g['rotation'] = rotation
    return g


def main():
    elements = []

    def add(e):
        elements.append(e)
        return e['uuid']

    # 16 pixels to a unit: this robot is 1.9 units tall, feet at y 0, its front to the north (-z), as Blockbench draws the front
    torso = add(cube('torso', [-4, 7, -2], [4, 19, 2], [0, 13, 0], (0, 0, 8)))
    leg_l = add(cube('leg left', [-4, 0, -2], [-0.5, 7, 2], [-2, 7, 0], (8, 0, 8)))
    leg_r = add(cube('leg right', [0.5, 0, -2], [4, 7, 2], [2, 7, 0], (8, 0, 8)))
    foot_l = add(cube('foot left', [-4.5, 0, -4], [-0.5, 1.5, 2], [-2, 0, 0], (16, 8, 8)))
    foot_r = add(cube('foot right', [0.5, 0, -4], [4.5, 1.5, 2], [2, 0, 0], (16, 8, 8)))
    arm_l = add(cube('arm left', [-7, 8, -1.5], [-4, 18, 1.5], [-5.5, 18, 0], (16, 0, 8)))
    arm_r = add(cube('arm right', [4, 8, -1.5], [7, 18, 1.5], [5.5, 18, 0], (16, 0, 8)))
    head = add(cube('head', [-4, 19, -4], [4, 27, 4], [0, 19, 0], (0, 8, 8), face_region=(8, 8, 8)))
    antenna = add(cube('antenna', [-0.5, 27, -0.5], [0.5, 30, 0.5], [0, 27, 0], (24, 0, 8)))
    ball = add(cube('ball', [-1.5, 30, -1.5], [1.5, 33, 1.5], [0, 30, 0], (24, 0, 8), rotation=[0, 45, 0]))
    outliner = [
        group('legs', [0, 7, 0], [group('leg left', [-2, 7, 0], [leg_l, foot_l]), group('leg right', [2, 7, 0], [leg_r, foot_r])]),
        torso,
        group('arm left', [-5.5, 18, 0], [arm_l], rotation=[0, 0, 25]),
        group('arm right', [5.5, 18, 0], [arm_r], rotation=[0, 0, -25]),
        group('head', [0, 19, 0], [head, group('antenna', [0, 27, 0], [antenna, ball])], rotation=[0, 20, 0]),
    ]
    data = base64.b64encode(texture()).decode()
    doc = {
        'meta': {'format_version': '4.9', 'model_format': 'free', 'box_uv': False},
        'name': 'robot', 'model_identifier': '', 'visible_box': [1, 1, 0], 'variable_placeholders': '', 'variable_placeholder_buttons': [],
        'timeline_setups': [], 'unhandled_root_fields': {}, 'resolution': {'width': W, 'height': H},
        'elements': elements, 'outliner': outliner,
        'textures': [{'path': '', 'name': 'robot.png', 'folder': '', 'namespace': '', 'id': '0', 'particle': False, 'render_mode': 'default', 'render_sides': 'auto',
                      'frame_time': 1, 'frame_order_type': 'loop', 'frame_order': '', 'frame_interpolate': False, 'visible': True, 'internal': True, 'saved': False,
                      'uuid': uid(), 'width': W, 'height': H, 'uv_width': W, 'uv_height': H, 'source': 'data:image/png;base64,' + data}],
    }
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, 'robot.bbmodel'), 'w') as f:
        json.dump(doc, f, indent=1)
    print('robot.bbmodel')


main()
