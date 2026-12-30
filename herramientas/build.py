"""Construye el paquete Java 1.21.4, el paquete Bedrock (Geyser) y los mapeos. Todo original."""
import json, os, shutil, uuid, zipfile, hashlib, random
from PIL import Image

OUT = 'out'
shutil.rmtree(OUT, ignore_errors=True)
J = f'{OUT}/java'; B = f'{OUT}/bedrock'
NS = 'farcraft'

# id, material base, cmd, nombre bedrock, tipo (generated/handheld), armadura
ITEMS = [
    ('espada_escarcha', 'diamond_sword', 7701, 'Espada de Escarcha', 'handheld', None),
    ('hacha_jarl', 'netherite_axe', 7702, 'Hacha del Jarl', 'handheld', None),
    ('martillo_trueno', 'mace', 7703, 'Martillo de Thor', 'handheld', None),
    ('pico_brasa', 'netherite_pickaxe', 7704, 'Pico de Brasa', 'handheld', None),
    ('daga_sombria', 'iron_sword', 7705, 'Daga Sombría', 'handheld', None),
    ('cuerno_guerra', 'goat_horn', 7706, 'Cuerno de Guerra', 'generated', None),
    ('amuleto_dragon', 'heart_of_the_sea', 7707, 'Amuleto del Dragón', 'generated', None),
    ('escudo_runico', 'shield', 7708, 'Escudo Rúnico', 'generated', None),
    ('abismo_casco', 'netherite_helmet', 7709, 'Yelmo del Abismo', 'generated', 'helmet'),
    ('abismo_pechera', 'netherite_chestplate', 7710, 'Coraza del Abismo', 'generated', 'chestplate'),
    ('abismo_grebas', 'netherite_leggings', 7711, 'Grebas del Abismo', 'generated', 'leggings'),
    ('abismo_botas', 'netherite_boots', 7712, 'Botas del Abismo', 'generated', 'boots'),
]
TRIMS = ['quartz', 'iron', 'netherite', 'redstone', 'copper', 'gold', 'emerald', 'diamond', 'lapis', 'amethyst', 'resin']


def vanilla(base):
    m = lambda n: {'type': 'minecraft:model', 'model': f'minecraft:item/{n}'}
    if base == 'goat_horn':
        return {'type': 'minecraft:condition', 'property': 'minecraft:using_item',
                'on_true': m('tooting_goat_horn'), 'on_false': m('goat_horn')}
    if base == 'shield':
        sp = lambda b: {'type': 'minecraft:special', 'base': f'minecraft:item/{b}', 'model': {'type': 'minecraft:shield'}}
        return {'type': 'minecraft:condition', 'property': 'minecraft:using_item',
                'on_false': sp('shield'), 'on_true': sp('shield_blocking')}
    if base.startswith('netherite_') and base.split('_')[1] in ('helmet', 'chestplate', 'leggings', 'boots'):
        return {'type': 'minecraft:select', 'property': 'minecraft:trim_material',
                'cases': [{'when': f'minecraft:{t}', 'model': m(f'{base}_{t}_trim')} for t in TRIMS],
                'fallback': m(base)}
    return m(base)


def w(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


# ---------- capas de armadura puesta (64x32), dibujadas por código ----------
def armor_layers():
    rnd = random.Random(7)
    K, D, D2, R, R2 = (18, 12, 16), (48, 34, 42), (62, 44, 54), (255, 42, 42), (170, 16, 24)

    def box(im, u, v, w_, h, d, front=None, edge=True):
        faces = [(u + d, v, w_, d), (u + d + w_, v, w_, d), (u, v + d, d, h), (u + d, v + d, w_, h),
                 (u + d + w_, v + d, d, h), (u + 2 * d + w_, v + d, w_, h)]
        for (x0, y0, fw, fh) in faces:
            for y in range(fh):
                for x in range(fw):
                    c = D if rnd.random() < .7 else D2
                    if edge and (x in (0, fw - 1) or y in (0, fh - 1)):
                        c = K
                    im.putpixel((x0 + x, y0 + y), c + (255,))
        return faces

    l1 = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
    # casco
    f = box(l1, 0, 0, 8, 8, 8)
    fx, fy = f[3][0], f[3][1]
    for x in range(1, 7):
        l1.putpixel((fx + x, fy + 3), K + (255,))
        l1.putpixel((fx + x, fy + 4), K + (255,))
    for x in (1, 2, 5, 6):
        l1.putpixel((fx + x, fy + 4), R + (255,))
    for y in range(5, 8):
        l1.putpixel((fx + 3, fy + y), K + (255,)); l1.putpixel((fx + 4, fy + y), K + (255,))
    for x in (0, 2, 5, 7):  # cresta de pinchos en la parte de arriba
        l1.putpixel((f[0][0] + x, f[0][1] + 3), R2 + (255,)); l1.putpixel((f[0][0] + x, f[0][1] + 4), R2 + (255,))
    # pechera (cuerpo y brazos)
    f = box(l1, 16, 16, 8, 12, 4)
    bx, by = f[3][0], f[3][1]
    for y in range(2, 10):
        l1.putpixel((bx + 3, by + y), R2 + (255,)); l1.putpixel((bx + 4, by + y), R2 + (255,))
    for (x, y) in [(3, 3), (4, 3), (2, 4), (5, 4), (3, 5), (4, 5)]:
        l1.putpixel((bx + x, by + y), R + (255,))
    f = box(l1, 40, 16, 4, 12, 4)
    for face in f[2:]:
        for x in range(face[2]):
            l1.putpixel((face[0] + x, face[1] + 1), R2 + (255,))
            l1.putpixel((face[0] + x, face[1] + 9), R + (255,))
    # botas (parte baja de las piernas, capa 1)
    f = box(l1, 0, 16, 4, 12, 4)
    for face in f[2:]:
        for y in range(0, 7):
            for x in range(face[2]):
                l1.putpixel((face[0] + x, face[1] + y), (0, 0, 0, 0))
        for x in range(face[2]):
            l1.putpixel((face[0] + x, face[1] + 8), R2 + (255,))
    for x in range(4):  # cara superior de la bota vacía
        for y in range(4):
            l1.putpixel((4 + x, 16 + y), (0, 0, 0, 0))

    l2 = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
    f = box(l2, 16, 16, 8, 12, 4)
    for face in f[2:]:
        for y in range(5, face[3]):
            for x in range(face[2]):
                l2.putpixel((face[0] + x, face[1] + y), (0, 0, 0, 0))
        for x in range(face[2]):
            l2.putpixel((face[0] + x, face[1] + 1), R2 + (255,))
    f = box(l2, 0, 16, 4, 12, 4)
    for face in f[2:]:
        for y in range(9, face[3]):
            for x in range(face[2]):
                l2.putpixel((face[0] + x, face[1] + y), (0, 0, 0, 0))
        l2.putpixel((face[0] + 1, face[1] + 5), R + (255,)); l2.putpixel((face[0] + 2, face[1] + 5), R + (255,))
    return l1, l2


l1, l2 = armor_layers()

# ---------- Java ----------
w(f'{J}/pack.mcmeta', {'pack': {'pack_format': 46, 'description': '§cFarcraft §7- objetos especiales'}})
Image.open('tex/abismo_pechera.png').resize((64, 64), Image.NEAREST).save(f'{J}/pack.png') if os.makedirs(J, exist_ok=True) is None else None
# modelos 3D convertidos (bb2java.py -> m3d/): id, material base, cmd
MODELOS_3D = [('espada_heroe', 'diamond_sword', 7713), ('capucha_celestial', 'netherite_helmet', 7714)]
porbase = {}
for (i, base, cmd, _, kind, _a) in ITEMS:
    os.makedirs(f'{J}/assets/{NS}/textures/item', exist_ok=True)
    shutil.copy(f'tex/{i}.png', f'{J}/assets/{NS}/textures/item/{i}.png')
    w(f'{J}/assets/{NS}/models/item/{i}.json', {'parent': f'minecraft:item/{kind}', 'textures': {'layer0': f'{NS}:item/{i}'}})
    porbase.setdefault(base, []).append((cmd, i))
for (i, base, cmd) in MODELOS_3D:
    shutil.copy(f'm3d/textures/item/{i}.png', f'{J}/assets/{NS}/textures/item/{i}.png')
    os.makedirs(f'{J}/assets/{NS}/models/item', exist_ok=True)
    shutil.copy(f'm3d/models/item/{i}.json', f'{J}/assets/{NS}/models/item/{i}.json')
    porbase.setdefault(base, []).append((cmd, i))
for base, lst in porbase.items():
    ent = []
    for cmd, i in sorted(lst):
        ent += [{'threshold': cmd, 'model': {'type': 'minecraft:model', 'model': f'{NS}:item/{i}'}},
                {'threshold': cmd + 0.5, 'model': vanilla(base)}]
    w(f'{J}/assets/minecraft/items/{base}.json', {'model': {
        'type': 'minecraft:range_dispatch', 'property': 'minecraft:custom_model_data', 'index': 0,
        'entries': ent, 'fallback': vanilla(base)}})
# armadura Celestial (texturas sacadas de Heavenly Mantle con gecko2armor.py)
w(f'{J}/assets/{NS}/equipment/celestial.json', {'layers': {
    'humanoid': [{'texture': f'{NS}:celestial'}], 'humanoid_leggings': [{'texture': f'{NS}:celestial'}]}})
for sub in ('humanoid', 'humanoid_leggings'):
    os.makedirs(f'{J}/assets/{NS}/textures/entity/equipment/{sub}', exist_ok=True)
    shutil.copy(f'm3d/equip/{sub}/celestial.png', f'{J}/assets/{NS}/textures/entity/equipment/{sub}/celestial.png')
w(f'{J}/assets/{NS}/equipment/abismo.json', {'layers': {
    'humanoid': [{'texture': f'{NS}:abismo'}], 'humanoid_leggings': [{'texture': f'{NS}:abismo'}]}})
for sub, im in (('humanoid', l1), ('humanoid_leggings', l2)):
    os.makedirs(f'{J}/assets/{NS}/textures/entity/equipment/{sub}', exist_ok=True)
    im.save(f'{J}/assets/{NS}/textures/entity/equipment/{sub}/abismo.png')

# ---------- Bedrock ----------
u = lambda s: str(uuid.uuid5(uuid.NAMESPACE_URL, 'farcraft-recursos-' + s))
w(f'{B}/manifest.json', {'format_version': 2, 'header': {
    'name': 'Farcraft objetos', 'description': 'Objetos especiales de Farcraft', 'uuid': u('header'),
    'version': [1, 0, 0], 'min_engine_version': [1, 20, 0]},
    'modules': [{'type': 'resources', 'uuid': u('module'), 'version': [1, 0, 0]}]})
shutil.copy(f'{J}/pack.png', f'{B}/pack_icon.png')
tdata = {}
os.makedirs(f'{B}/textures/items', exist_ok=True)
os.makedirs(f'{B}/textures/models/armor', exist_ok=True)
l1.save(f'{B}/textures/models/armor/abismo_1.png'); l2.save(f'{B}/textures/models/armor/abismo_2.png')
mappings = {}
for (i, base, cmd, nombre, kind, arm) in ITEMS:
    shutil.copy(f'tex/{i}.png', f'{B}/textures/items/{i}.png')
    tdata[i] = {'textures': f'textures/items/{i}'}
    e = {'name': i, 'display_name': nombre, 'custom_model_data': cmd, 'icon': i, 'allow_offhand': True,
         'texture_size': 16}
    if kind == 'handheld':
        e['display_handheld'] = True
    if arm:
        e['armor_type'] = arm; e['protection_value'] = {'helmet': 3, 'chestplate': 8, 'leggings': 6, 'boots': 3}[arm]
        w(f'{B}/attachables/{i}.json', {'format_version': '1.10.0', 'minecraft:attachable': {'description': {
            'identifier': f'geyser_custom:{i}',
            'materials': {'default': 'armor', 'enchanted': 'armor_enchanted'},
            'textures': {'default': 'textures/models/armor/abismo_' + ('2' if arm == 'leggings' else '1'),
                         'enchanted': 'textures/misc/enchanted_item_glint'},
            'geometry': {'default': f'geometry.humanoid.armor.{arm}'},
            'scripts': {'parent_setup': f'variable.{arm}_layer_visible = 0.0;'},
            'render_controllers': ['controller.render.armor']}}})
    mappings.setdefault(f'minecraft:{base}', []).append(e)
w(f'{B}/textures/item_texture.json', {'resource_pack_name': 'farcraft', 'texture_name': 'atlas.items', 'texture_data': tdata})
w(f'{OUT}/farcraft_mappings.json', {'format_version': '1', 'items': mappings})


def zipdir(src, dst):
    with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(src):
            for fn in sorted(files):
                p = os.path.join(root, fn)
                zi = zipfile.ZipInfo(os.path.relpath(p, src).replace('\\', '/'), (2026, 1, 1, 0, 0, 0))
                zi.compress_type = zipfile.ZIP_DEFLATED
                z.writestr(zi, open(p, 'rb').read())


zipdir(J, f'{OUT}/farcraft-java.zip')
zipdir(B, f'{OUT}/farcraft-bedrock.mcpack')
print('sha1', hashlib.sha1(open(f'{OUT}/farcraft-java.zip', 'rb').read()).hexdigest())
big = Image.new('RGBA', (64 * 2 + 24, 32 * 2 * 2 + 24), (90, 90, 90, 255))
big.paste(l1.resize((128, 64), Image.NEAREST), (8, 8)); big.paste(l2.resize((128, 64), Image.NEAREST), (8, 80))
big.save('armor_preview.png')
