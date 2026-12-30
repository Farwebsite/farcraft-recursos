"""Saca la parte de la cabeza (grupo armorHead) de un .bbmodel de GeckoLib y la convierte
en un modelo de ítem de Java 1.21.4 que se ve puesto en la cabeza.
Uso: python gecko2helm.py modelo.bbmodel salida_dir nombre [grupo]"""
import json, sys, base64, itertools, math, os
import numpy as np

src, outdir, name = sys.argv[1:4]
grupo = sys.argv[4] if len(sys.argv) > 4 else 'armorHead'
d = json.load(open(src, encoding='utf-8'))
TW, TH = d['resolution']['width'], d['resolution']['height']


def R(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == 'x': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def euler(r):
    r = r or [0, 0, 0]
    return R('z', r[2]) @ R('y', r[1]) @ R('x', r[0])


CUBE = []
for perm in itertools.permutations(range(3)):
    for signs in itertools.product((1, -1), repeat=3):
        m = np.zeros((3, 3))
        for i in range(3): m[i, perm[i]] = signs[i]
        if round(np.linalg.det(m)) == 1: CUBE.append(m)
DIRS = {'north': (0, 0, -1), 'south': (0, 0, 1), 'east': (1, 0, 0), 'west': (-1, 0, 0), 'up': (0, 1, 0), 'down': (0, -1, 0)}
UV = {'north': ((-1, 0, 0), (0, -1, 0)), 'south': ((1, 0, 0), (0, -1, 0)), 'east': ((0, 0, -1), (0, -1, 0)),
      'west': ((0, 0, 1), (0, -1, 0)), 'up': ((1, 0, 0), (0, 0, 1)), 'down': ((1, 0, 0), (0, 0, -1))}

els = {e['uuid']: e for e in d['elements']}
gs = {g['uuid']: g for g in d.get('groups', [])}
cubos = []  # (elemento, matriz A, vector b) en coordenadas del jugador


def walk(nodes, A, b, dentro):
    for n in nodes:
        if isinstance(n, str):
            if dentro:
                cubos.append((els[n], A, b))
            continue
        g = gs.get(n['uuid'], n)
        if g.get('export') is False: continue
        o = np.array(g.get('origin', [0, 0, 0]), float)
        G = euler(g.get('rotation'))
        # p -> A·(o + G·(p - o)) + b
        A2 = A @ G; b2 = A @ (o - G @ o) + b
        walk(n.get('children', []), A2, b2, dentro or g.get('name') == grupo)


walk(d['outliner'], np.eye(3), np.zeros(3), False)

out = []; worst = 0
for e, A, b in cubos:
    if e.get('export') is False: continue
    inf = e.get('inflate') or 0
    f = np.array(e['from'], float) - inf; t = np.array(e['to'], float) + inf
    oc = np.array(e.get('origin', [0, 0, 0]), float); Rc = euler(e.get('rotation'))
    M = A @ Rc  # rotación total del cubo
    cl = (f + t) / 2
    cw = A @ (oc + Rc @ (cl - oc)) + b  # centro en el mundo
    best = None
    for C in CUBE:
        for ax in 'xyz':
            for ang in (-45, -22.5, 0, 22.5, 45):
                err = np.abs(M - R(ax, ang) @ C).sum()
                if best is None or err < best[0] - 1e-9: best = (err, C, ax, ang)
    err, C, ax, ang = best; worst = max(worst, err)
    half = np.abs(C @ ((t - f) / 2))
    faces = {}
    for fn, fc in e['faces'].items():
        if fc.get('texture') is None: continue
        n2 = next(k for k, v in DIRS.items() if v == tuple(int(round(x)) for x in C @ np.array(DIRS[fn])))
        u, v = (C @ np.array(a) for a in UV[fn]); U, V = (np.array(a) for a in UV[n2])
        rot = fc.get('rotation', 0) or 0
        if np.allclose(u, U) and np.allclose(v, V): pass
        elif np.allclose(u, -U) and np.allclose(v, -V): rot += 180
        elif np.allclose(u, V) and np.allclose(v, -U): rot += 90
        elif np.allclose(u, -V) and np.allclose(v, U): rot += 270
        uv = [fc['uv'][0] * 16 / TW, fc['uv'][1] * 16 / TH, fc['uv'][2] * 16 / TW, fc['uv'][3] * 16 / TH]
        x = {'uv': [round(q, 4) for q in uv], 'texture': '#0'}
        if rot % 360: x['rotation'] = rot % 360
        faces[n2] = x
    out.append({'c': cw, 'h': half, 'ax': ax, 'ang': ang, 'faces': faces})

# espacio del jugador -> espacio del ítem en la cabeza: centro de la cabeza (0,28,0) -> (8,8,8), 1 px = 1,6 unidades
K = 1.6
ext = max(max(np.abs(K * (o['c'] - [0, 28, 0])) + K * o['h']) for o in out)
s = min(1.0, 23.9 / ext)
elements = []
for o in out:
    c = np.array([8, 8, 8]) + K * s * (o['c'] - np.array([0, 28, 0])); h = K * s * o['h']
    el = {'from': [round(q, 4) for q in c - h], 'to': [round(q, 4) for q in c + h], 'faces': o['faces']}
    if o['ang']: el['rotation'] = {'angle': o['ang'], 'axis': o['ax'], 'origin': [round(q, 4) for q in c]}
    elements.append(el)
disp = {'head': {'scale': [round(1 / s, 4)] * 3},
        'gui': {'rotation': [25, 200, 0], 'scale': [round(0.55 / s, 4)] * 3},
        'ground': {'scale': [round(0.4 / s, 4)] * 3},
        'fixed': {'rotation': [0, 180, 0], 'scale': [round(0.6 / s, 4)] * 3},
        'thirdperson_righthand': {'rotation': [75, 45, 0], 'translation': [0, 2.5, 0], 'scale': [round(0.375 / s, 4)] * 3},
        'firstperson_righthand': {'rotation': [0, 45, 0], 'scale': [round(0.4 / s, 4)] * 3}}
os.makedirs(f'{outdir}/models/item', exist_ok=True); os.makedirs(f'{outdir}/textures/item', exist_ok=True)
open(f'{outdir}/textures/item/{name}.png', 'wb').write(base64.b64decode(d['textures'][0]['source'].split(',', 1)[1]))
json.dump({'texture_size': [TW, TH], 'textures': {'0': f'farcraft:item/{name}', 'particle': f'farcraft:item/{name}'},
           'elements': elements, 'display': disp}, open(f'{outdir}/models/item/{name}.json', 'w'), indent=1)
print('cubos', len(elements), 'escala', round(s, 3), 'error máx rotación', round(worst, 3))
