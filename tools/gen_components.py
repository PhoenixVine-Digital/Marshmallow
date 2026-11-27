"""Writes typed HC structs and loaders from a components.json.

    python gen_components.py <components.json> <out.hotc>

For each component, e.g. "Health" with fields hp, max, it writes
    struct Health { hp: Float, max: Float }
    fn health_of(e: &SceneEntity) -> Option<Health>      (None when the entry has no such component)
Field types: float, int, bool, string. Defaults fill any field an entry does not hold.
"""
import json
import re
import sys

TYPES = {'float': 'Float', 'int': 'Int', 'bool': 'Bool', 'string': 'String'}
READ = {'float': 'scene_comp_num', 'int': 'scene_comp_int', 'bool': 'scene_comp_bool', 'string': 'scene_comp_str'}
BS = chr(92)


def snake(name):
    return re.sub(r'(?<!^)(?=[A-Z])', '_', name).lower()


def literal(kind, v):
    if kind == 'float':
        return repr(float(v)) + 'f'
    if kind == 'int':
        return str(int(v))
    if kind == 'bool':
        return 'true' if v else 'false'
    t = str(v)
    for ch in (BS, '"', '{', '}'):
        t = t.replace(ch, BS + ch)
    return '"' + t + '"'


def default_of(kind):
    return {'float': 0.0, 'int': 0, 'bool': False, 'string': ''}[kind]


def generate(doc):
    out = ['// Written by Marshmallow/tools/gen_components.py from components.json. Do not edit; change the definitions and run it again.', '']
    for name, fields in doc['components'].items():
        out.append('struct %s {' % name)
        for f, spec in fields.items():
            out.append('    %s: %s,' % (f, TYPES[spec['type']]))
        out.append('}')
        out.append('')
        out.append('fn %s_of(e: &SceneEntity) -> Option<%s> {' % (snake(name), name))
        out.append('    if !scene_has_component(e, "%s") { return None; }' % name)
        out.append('    return Some { value: %s {' % name)
        for f, spec in fields.items():
            k = spec['type']
            out.append('        %s: %s(e, "%s", "%s", %s),' % (f, READ[k], name, f, literal(k, spec.get('default', default_of(k)))))
        out.append('    } };')
        out.append('}')
        out.append('')
    return '\n'.join(out)


if __name__ == '__main__':
    doc = json.load(open(sys.argv[1]))
    open(sys.argv[2], 'w', newline='\n').write(generate(doc))
    print('wrote', sys.argv[2], len(doc['components']), 'components')
