"""Escribe data/textos/<tema>.json: el articulado vigente de cada tema común, para estudiar dentro de la app."""
import json, pathlib, re, sys
from leyes import articulos
R = pathlib.Path(__file__).resolve().parent.parent
LEYES = json.loads((R/'data'/'leyes.json').read_text(encoding='utf-8'))
D = R/'data'/'textos'; D.mkdir(exist_ok=True)
cache = {}
for t in json.loads((R/'data'/'temas.json').read_text(encoding='utf-8')):
    out = []
    for p in t['preceptos']:
        try:
            A = cache.get(p['ley']) or cache.setdefault(p['ley'], articulos(LEYES[p['ley']]['boe']))
        except RuntimeError as x:      # el BOE no responde: valen los últimos textos comprobados, que están en el repositorio
            print(f'::warning::{x}. Se usan los textos guardados; se volverá a comprobar en la próxima ejecución.')
            sys.exit(0 if all((D/f"{z['id']}.json").exists() for z in json.loads((R/'data'/'temas.json').read_text(encoding='utf-8')) if z['preceptos']) else 1)
        rangos = [tuple(int(x) for x in (r.split('-') * 2)[:2]) for r in p['arts'].split(',')]
        arts = [{'n': n, 'titulo': a['titulo'], 'p': a['parrafos'], 'desde': a['desde'], 'b': a['bloque']} for n, a in A.items() if any(i <= int(re.match(r'\d+', n)[0]) <= f for i, f in rangos)]
        if not arts:
            sys.exit(f"Sin artículos: {t['id']} {p}")
        out.append({'ley': p['ley'], 'arts': arts})
    (D/f"{t['id']}.json").write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
print(sum(f.stat().st_size for f in D.iterdir()) // 1024, 'KB de articulado')
