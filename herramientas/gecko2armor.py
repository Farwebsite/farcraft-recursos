"""Pasa las piezas principales (cuerpo, brazos, piernas, botas) de la armadura GeckoLib "Heavenly Mantle"
a las dos capas planas de armadura de Java (64x32). Cada cara del cubo original se reescala a la cara
equivalente del cubo de armadura del juego. Uso: python gecko2armor.py modelo.bbmodel salida_dir nombre"""
import json, sys, base64, io, os
from PIL import Image

src, outdir, name = sys.argv[1:4]
d = json.load(open(src, encoding='utf-8'))
tex = Image.open(io.BytesIO(base64.b64decode(d['textures'][0]['source'].split(',', 1)[1]))).convert('RGBA')


def caras(u, v, w, h, dd):
    return {'up': (u + dd, v, w, dd), 'down': (u + dd + w, v, w, dd), 'east': (u, v + dd, dd, h),
            'front': (u + dd, v + dd, w, h), 'west': (u + dd + w, v + dd, dd, h), 'back': (u + 2 * dd + w, v + dd, w, h)}


def copiar(dst, src_box, dst_box, filas=None):
    """src_box/dst_box = (u, v, w, h, d) en UV de caja. filas=(desde, hasta) en fracción de alto destino."""
    s = caras(*src_box); t = caras(*dst_box)
    for k in s:
        su, sv, sw, sh = s[k]; tu, tv, tw, th = t[k]
        if sw <= 0 or sh <= 0 or tw <= 0 or th <= 0: continue
        img = tex.crop((su, sv, su + sw, sv + sh)).resize((tw, th), Image.NEAREST)
        if filas and k not in ('up', 'down'):
            a, b = int(round(filas[0] * th)), int(round(filas[1] * th))
            img2 = Image.new('RGBA', (tw, th)); src_rows = img.resize((tw, max(1, b - a)), Image.NEAREST)
            img2.paste(src_rows, (0, a)); img = img2
            dst.alpha_composite(img, (tu, tv))
        else:
            dst.alpha_composite(img, (tu, tv))


l1 = Image.new('RGBA', (64, 32)); l2 = Image.new('RGBA', (64, 32))
# capa 1: pecho (cubo 9x13x5 en 0,102) -> cuerpo 8x12x4 en 16,16
copiar(l1, (0, 102, 9, 13, 5), (16, 16, 8, 12, 4))
# brazos: hombrera (5x6x5 en 66,60) arriba y puño (5x4x5 en 28,110) abajo -> brazo 4x12x4 en 40,16
copiar(l1, (66, 60, 5, 6, 5), (40, 16, 4, 12, 4), filas=(0, 0.45))
copiar(l1, (28, 110, 5, 4, 5), (40, 16, 4, 12, 4), filas=(0.7, 1.0))
# botas (5x3x5 en 86,100) -> parte baja de la pierna 4x12x4 en 0,16
copiar(l1, (86, 100, 5, 3, 5), (0, 16, 4, 12, 4), filas=(0.72, 1.0))
# capa 2: piernas (5x15x5 en 71,103) -> pierna 4x12x4 en 0,16, y cintura (9x4x5 en 43,114) -> cuerpo arriba
copiar(l2, (71, 103, 5, 15, 5), (0, 16, 4, 12, 4))
copiar(l2, (43, 114, 9, 4, 5), (16, 16, 8, 12, 4), filas=(0, 0.4))
os.makedirs(f'{outdir}/humanoid', exist_ok=True); os.makedirs(f'{outdir}/humanoid_leggings', exist_ok=True)
l1.save(f'{outdir}/humanoid/{name}.png'); l2.save(f'{outdir}/humanoid_leggings/{name}.png')
big = Image.new('RGBA', (256, 280), (70, 70, 70, 255))
big.alpha_composite(l1.resize((256, 128), Image.NEAREST), (0, 0)); big.alpha_composite(l2.resize((256, 128), Image.NEAREST), (0, 148))
big.save(f'{outdir}/{name}_preview.png'); print('ok')
