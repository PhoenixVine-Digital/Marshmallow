"""A high-poly test model in the shape Blender exports: a .glb with one textured UV sphere (many triangles, 32-bit indices, an embedded PNG, a base colour factor, one
node), to time the loader and the drawing. Usage: python make_highpoly.py <rings> <out.glb>"""
import json, math, struct, sys, zlib, random

rings = int(sys.argv[1])
out = sys.argv[2]
segs = rings * 2


def png(pixels):
    h, w = len(pixels), len(pixels[0])
    raw = b''.join(b'\x00' + b''.join(bytes(p) for p in row) for row in pixels)

    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


rnd = random.Random(1)
pic = png([[(230 if (x // 16 + y // 16) % 2 else 120, 150 + rnd.randint(-10, 10), 200 if (x // 8) % 2 else 90) for x in range(256)] for y in range(256)])
pos, nrm, uv, idx = [], [], [], []
for r in range(rings + 1):
    th = math.pi * r / rings
    for s in range(segs + 1):
        ph = 2 * math.pi * s / segs
        x, y, z = math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)
        pos.append((x, y, z)); nrm.append((x, y, z)); uv.append((s / segs, r / rings))
for r in range(rings):
    for s in range(segs):
        a = r * (segs + 1) + s
        b = a + segs + 1
        idx += [a, b, a + 1, a + 1, b, b + 1]
blob = bytearray()
views, accs = [], []


def add(data, comp, count, kind, extra=None):
    while len(blob) % 4:
        blob.append(0)
    views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(data)})
    blob.extend(data)
    a = {'bufferView': len(views) - 1, 'componentType': comp, 'count': count, 'type': kind}
    a.update(extra or {})
    accs.append(a)
    return len(accs) - 1


a_pos = add(b''.join(struct.pack('<3f', *p) for p in pos), 5126, len(pos), 'VEC3', {'min': [-1, -1, -1], 'max': [1, 1, 1]})
a_nrm = add(b''.join(struct.pack('<3f', *p) for p in nrm), 5126, len(nrm), 'VEC3')
a_uv = add(b''.join(struct.pack('<2f', *p) for p in uv), 5126, len(uv), 'VEC2')
a_idx = add(struct.pack('<%dI' % len(idx), *idx), 5125, len(idx), 'SCALAR')
while len(blob) % 4:
    blob.append(0)
views.append({'buffer': 0, 'byteOffset': len(blob), 'byteLength': len(pic)})
blob.extend(pic)
doc = {'asset': {'version': '2.0', 'generator': 'Khronos glTF Blender I/O (like)'}, 'scene': 0, 'scenes': [{'nodes': [0]}], 'nodes': [{'name': 'Sphere', 'mesh': 0}],
       'meshes': [{'primitives': [{'attributes': {'POSITION': a_pos, 'NORMAL': a_nrm, 'TEXCOORD_0': a_uv}, 'indices': a_idx, 'material': 0}]}],
       'materials': [{'pbrMetallicRoughness': {'baseColorFactor': [1, 1, 1, 1], 'baseColorTexture': {'index': 0}, 'metallicFactor': 0, 'roughnessFactor': 0.5}}],
       'textures': [{'source': 0, 'sampler': 0}], 'images': [{'bufferView': len(views) - 1, 'mimeType': 'image/png'}], 'samplers': [{'magFilter': 9729, 'minFilter': 9987}],
       'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(blob)}]}
text = json.dumps(doc, separators=(',', ':')).encode()
while len(text) % 4:
    text += b' '
total = 12 + 8 + len(text) + 8 + len(blob)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, total) + struct.pack('<I4s', len(text), b'JSON') + text + struct.pack('<I4s', len(blob), b'BIN\x00') + bytes(blob))
print(out, len(idx) // 3, 'triangles,', len(pos), 'vertices')
