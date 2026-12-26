"""Avisa si cambia el documento oficial de una norma que el BOE no publica (data/normas). No falla ni modifica los textos.
Uso: python3 scripts/fuentes.py [--guarda]     (--guarda: anota la huella actual, después de revisar los textos)"""
import concurrent.futures, hashlib, json, pathlib, sys, urllib.request
R = pathlib.Path(__file__).resolve().parent.parent
F = R/'data'/'normas_huellas.json'


def huella(url):
    try:
        r = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (oraculoauxiliar)'})
        return hashlib.sha256(urllib.request.urlopen(r, timeout=40).read()).hexdigest()
    except (OSError, ValueError):
        return None


leyes = json.loads((R/'data'/'leyes.json').read_text(encoding='utf-8'))
urls = sorted({x['url'] for x in leyes.values() if x.get('url', '').endswith('.pdf')})   # las páginas web cambian sin que cambie su contenido
with concurrent.futures.ThreadPoolExecutor(6) as p:
    hoy = dict(zip(urls, p.map(huella, urls)))
antes = json.loads(F.read_text(encoding='utf-8')) if F.exists() else {}
nombre = lambda u: ', '.join(x['corto'] for x in leyes.values() if x.get('url') == u)
if '--guarda' in sys.argv:
    F.write_text(json.dumps({u: h or antes.get(u) for u, h in hoy.items()}, indent=1), encoding='utf-8')
    antes = hoy
cambian = [u for u in urls if hoy[u] and hoy[u] != antes.get(u)]
print(f'{len(urls)} documentos de universidades: {len(cambian)} con cambios, {sum(not h for h in hoy.values())} sin respuesta')
for u in cambian:
    print(f'::warning::Ha cambiado el documento de {nombre(u)}: revisa data/normas. {u}')
for u in urls:
    if not hoy[u]:
        print(f'- No se pudo comprobar {nombre(u)}: {u}')
