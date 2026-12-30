"""Crea el modelo de BetterModel 'celestial': cuerpo del jugador (huesos con su skin, sacados de
steve.bbmodel) + piezas 3D de la armadura Heavenly Mantle pegadas a cada hueso + animaciones idle/walk.
Uso: python bm_celestial.py steve.bbmodel heavenly-mantle.bbmodel salida.bbmodel"""
import json, sys, uuid, copy

steve_p, mantle_p, out_p = sys.argv[1:4]
S = json.load(open(steve_p, encoding='utf-8'))
M = json.load(open(mantle_p, encoding='utf-8'))
K = 0.9375  # escala del cuerpo de steve.bbmodel respecto al jugador vanilla
U = lambda: str(uuid.uuid4())

# --- huesos de destino en steve (por nombre) ---
sg = {g['uuid']: g for g in S.get('groups', [])}
def find(nodes, name):
    for n in nodes:
        if isinstance(n, dict):
            if sg.get(n['uuid'], n)['name'] == name: return n
            r = find(n.get('children', []), name)
            if r: return r
dest = {'armorHead': 'h_ph_head', 'armorBody': 'pc_chest', 'armorRightArm': 'pra_right_arm',
        'armorLeftArm': 'pla_left_arm', 'armorLeftLeg': 'pll_left_leg', 'armorLeftBoot': 'pll_left_leg',
        'armorRightLeg': 'prl_right_leg', 'armorRightBoot': 'prl_right_leg', 'armorWaist': 'phip_hip'}

# --- texturas: 0 = plantilla de skin (64), 1 = celestial (128) ---
S['textures'][0].setdefault('uv_width', 64); S['textures'][0].setdefault('uv_height', 64)
t = copy.deepcopy(M['textures'][0]); t['uuid'] = U(); t['name'] = 'celestial.png'; t['id'] = '1'
t['uv_width'] = M['resolution']['width']; t['uv_height'] = M['resolution']['height']
S['textures'].append(t)

mg = {g['uuid']: g for g in M.get('groups', [])}
me = {e['uuid']: e for e in M['elements']}
sc = lambda v: [round(x * K, 5) for x in v]

def copia_elem(e):
    e = copy.deepcopy(e); e['uuid'] = U()
    e['from'] = sc(e['from']); e['to'] = sc(e['to']); e['origin'] = sc(e.get('origin', [0, 0, 0]))
    if e.get('inflate'): e['inflate'] = round(e['inflate'] * K, 5)
    for f in e['faces'].values():
        if f.get('texture') is not None: f['texture'] = 1
    e['box_uv'] = False
    S['elements'].append(e); return e['uuid']

def copia_grupo(node, prefijo):
    """copia un subgrupo (con sus cubos y subgrupos) con nombre seguro"""
    g = mg[node['uuid']]; nid = U()
    ng = {'name': prefijo + g['name'].lower(), 'uuid': nid, 'origin': sc(g.get('origin', [0, 0, 0])),
          'rotation': g.get('rotation', [0, 0, 0]), 'export': True, 'visibility': True}
    S['groups'].append(ng); sg[nid] = ng
    hijos = []
    for c in node.get('children', []):
        hijos.append(copia_elem(me[c]) if isinstance(c, str) else copia_grupo(c, prefijo))
    return {'uuid': nid, 'isOpen': False, 'children': hijos} if True else None

total = 0
def recorre(nodes):
    global total
    for n in nodes:
        if not isinstance(n, dict): continue
        name = mg[n['uuid']]['name']
        if name in dest:
            tgt = find(S['outliner'], dest[name])
            # los huesos del jugador (ph, pc, pra...) solo pintan la skin: la armadura va en un subgrupo propio
            og = sg[tgt['uuid']]
            wid = U(); wg = {'name': 'cel_' + name.lower(), 'uuid': wid, 'origin': list(og.get('origin', [0, 0, 0])),
                             'rotation': [0, 0, 0], 'export': True, 'visibility': True}
            S['groups'].append(wg); sg[wid] = wg
            w = {'uuid': wid, 'isOpen': False, 'children': []}
            tgt['children'].append(w)
            for c in n.get('children', []):
                if isinstance(c, str): w['children'].append(copia_elem(me[c])); total += 1
                else: w['children'].append(copia_grupo(c, 'cel_'))
        else:
            recorre(n.get('children', []))  # los cubos de bipedX (cuerpo de muestra) se descartan
recorre(M['outliner'])

# --- animaciones ---
def kf(t, x, y=0, z=0):
    return {'channel': 'rotation', 'data_points': [{'x': str(x), 'y': str(y), 'z': str(z)}], 'uuid': U(),
            'time': t, 'color': -1, 'interpolation': 'linear'}
def anim(name, length, tracks):
    a = {'uuid': U(), 'name': name, 'loop': 'loop', 'override': False, 'length': length, 'snapping': 20,
         'selected': False, 'anim_time_update': '', 'blend_weight': '', 'start_delay': '', 'loop_delay': '', 'animators': {}}
    for bone, keys in tracks.items():
        g = find(S['outliner'], bone)
        a['animators'][g['uuid']] = {'name': bone, 'type': 'bone', 'keyframes': keys}
    return a
sw = 35
walk = anim('walk', 1.0, {
    'prl_right_leg': [kf(0, sw), kf(0.5, -sw), kf(1.0, sw)],
    'pll_left_leg': [kf(0, -sw), kf(0.5, sw), kf(1.0, -sw)],
    'pra_right_arm': [kf(0, -sw), kf(0.5, sw), kf(1.0, -sw)],
    'pla_left_arm': [kf(0, sw), kf(0.5, -sw), kf(1.0, sw)]})
idle = anim('idle', 3.0, {
    'pra_right_arm': [kf(0, 0, 0, 2), kf(1.5, 0, 0, 5), kf(3.0, 0, 0, 2)],
    'pla_left_arm': [kf(0, 0, 0, -2), kf(1.5, 0, 0, -5), kf(3.0, 0, 0, -2)]})
S['animations'] = [idle, walk]
S['name'] = 'celestial'
json.dump(S, open(out_p, 'w', encoding='utf-8'))
print('ok: cubos sueltos', total, 'elementos', len(S['elements']), 'grupos', len(S['groups']))
