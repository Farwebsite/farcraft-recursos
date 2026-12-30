"""Convierte un .bbmodel (formato java_block) a modelo de ítem de Java 1.21.4.
Las rotaciones que Java no admite se descomponen en giros de 90° (horneados en el cubo)
más un giro residual en un eje redondeado a múltiplos de 22,5°.
Uso: python bb2java.py modelo.bbmodel salida_dir nombre"""
import json, sys, base64, itertools, math, os
import numpy as np

src, outdir, name = sys.argv[1:4]
d = json.load(open(src, encoding='utf-8'))
res_w = d['resolution']['width']; res_h = d['resolution']['height']


def R(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == 'x': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


# las 24 rotaciones del cubo
CUBE = []
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        m = np.zeros((3, 3))
        for i in range(3): m[i, perm[i]] = signs[i]
        if round(np.linalg.det(m)) == 1: CUBE.append(m)

DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
UV = {  # eje u (derecha) y v (abajo) de la textura en cada cara
    'north': ((-1, 0, 0), (0, -1, 0)), 'south': ((1, 0, 0), (0, -1, 0)),
    'east': ((0, 0, -1), (0, -1, 0)), 'west': ((0, 0, 1), (0, -1, 0)),
    'up': ((1, 0, 0), (0, 0, 1)), 'down': ((1, 0, 0), (0, 0, -1))}


def vec_name(v):
    v = tuple(int(round(x)) for x in v)
    return next(k for k, n in DIRS.items() if n == v)


els = []
worst = 0
for e in d['elements']:
    if e.get('export') is False: continue
    rx, ry, rz = e.get('rotation', [0, 0, 0])
    M = R('z', rz) @ R('y', ry) @ R('x', rx)
    best = None
    for C in CUBE:
        for ax in 'xyz':
            for ang in (-45, -22.5, 0, 22.5, 45):
                err = np.abs(M - R(ax, ang) @ C).sum()
                if best is None or err < best[0] - 1e-9 or (abs(err - best[0]) < 1e-9 and ang == 0):
                    best = (err, C, ax, ang)
    err, C, ax, ang = best
    worst = max(worst, err)
    o = np.array(e.get('origin', [8, 8, 8]), float)
    corners = [np.array([x, y, z], float) for x in (e['from'][0], e['to'][0]) for y in (e['from'][1], e['to'][1]) for z in (e['from'][2], e['to'][2])]
    pts = [o + C @ (p - o) for p in corners]
    fr = [min(p[i] for p in pts) for i in range(3)]; to = [max(p[i] for p in pts) for i in range(3)]
    faces = {}
    for fn, f in e['faces'].items():
        if f.get('texture') is None: continue
        n2 = vec_name(C @ np.array(DIRS[fn]))
        u, v = (C @ np.array(a) for a in UV[fn])
        U, V = (np.array(a) for a in UV[n2])
        uv = [f['uv'][0] * 16 / res_w, f['uv'][1] * 16 / res_h, f['uv'][2] * 16 / res_w, f['uv'][3] * 16 / res_h]
        rot = (f.get('rotation', 0) or 0)
        if np.allclose(u, U) and np.allclose(v, V): pass
        elif np.allclose(u, -U) and np.allclose(v, -V): rot += 180
        elif np.allclose(u, V) and np.allclose(v, -U): rot += 90
        elif np.allclose(u, -V) and np.allclose(v, U): rot += 270
        else: raise SystemExit('cara rara')
        face = {'uv': [round(x, 4) for x in uv], 'texture': '#0'}
        if rot % 360: face['rotation'] = rot % 360
        faces[n2] = face
    el = {'from': fr, 'to': to, 'faces': faces}
    if ang:
        el['rotation'] = {'angle': ang, 'axis': ax, 'origin': list(o)}
    els.append(el)

# Java limita las coordenadas a [-16, 32]: se encoge alrededor de (8,8,8) y se compensa en display
ext = max(max(abs(c - 8) for c in el['from'] + el['to']) for el in els)
s = min(1.0, 24 / ext)
for el in els:
    el['from'] = [round(8 + (c - 8) * s, 4) for c in el['from']]
    el['to'] = [round(8 + (c - 8) * s, 4) for c in el['to']]
    if 'rotation' in el:
        el['rotation']['origin'] = [round(8 + (c - 8) * s, 4) for c in el['rotation']['origin']]
disp = {}
for k, v in d.get('display', {}).items():
    v = dict(v)
    sc = [x / s for x in v.get('scale', [1, 1, 1])]
    v['scale'] = [round(min(4, x), 4) for x in sc]
    disp[k] = v
disp.setdefault('gui', {'rotation': [30, 225, 0], 'scale': [round(min(4, 0.6 / s), 4)] * 3})

os.makedirs(f'{outdir}/models/item', exist_ok=True); os.makedirs(f'{outdir}/textures/item', exist_ok=True)
png = d['textures'][0]['source'].split(',', 1)[1]
open(f'{outdir}/textures/item/{name}.png', 'wb').write(base64.b64decode(png))
json.dump({'texture_size': [res_w, res_h], 'textures': {'0': f'farcraft:item/{name}', 'particle': f'farcraft:item/{name}'},
           'elements': els, 'display': disp}, open(f'{outdir}/models/item/{name}.json', 'w'), indent=1)
print('elementos', len(els), 'escala', round(s, 3), 'error máx rotación', round(worst, 3))
