"""Une el paquete que genera BetterModel (build.zip) con el nuestro. Uso:
python merge_bm.py nuestro.zip build.zip salida.zip  -> imprime el sha1"""
import zipfile, json, sys, hashlib

ours, bm, out = sys.argv[1:4]
zo = zipfile.ZipFile(ours); zb = zipfile.ZipFile(bm)
meta = json.loads(zo.read('pack.mcmeta').decode('utf-8'))
bmeta = json.loads(zb.read('pack.mcmeta').decode('utf-8'))
for k in ('supported_formats', 'min_format', 'max_format'):
    if k in bmeta['pack']: meta['pack'][k] = bmeta['pack'][k]
meta['overlays'] = bmeta.get('overlays', {})
w = zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED)
vistos = set()
for z in (zo, zb):
    for it in z.infolist():
        if it.filename in ('pack.mcmeta',) or it.filename in vistos or it.is_dir(): continue
        vistos.add(it.filename); w.writestr(it.filename, z.read(it.filename))
w.writestr('pack.mcmeta', json.dumps(meta, ensure_ascii=False, indent=1))
w.close()
print(len(vistos), 'archivos', hashlib.sha1(open(out, 'rb').read()).hexdigest())
