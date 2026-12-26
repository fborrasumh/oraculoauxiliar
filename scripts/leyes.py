"""Lee los textos consolidados del BOE (API de datos abiertos) y devuelve la versión vigente de cada artículo.
Las normas que el BOE no publica (las de las universidades) se leen de data/normas/<CLAVE>.json, extraídas de su PDF oficial."""
import datetime, json, pathlib, re, time, urllib.request, xml.etree.ElementTree as ET

CACHE = pathlib.Path(__file__).resolve().parent.parent / '.cache'
API = 'https://www.boe.es/datosabiertos/api/legislacion-consolidada/id/'
U = {'primero': 1, 'uno': 1, 'segundo': 2, 'dos': 2, 'tercero': 3, 'tres': 3, 'cuarto': 4, 'cuatro': 4, 'quinto': 5, 'cinco': 5, 'sexto': 6, 'seis': 6,
     'séptimo': 7, 'siete': 7, 'octavo': 8, 'ocho': 8, 'noveno': 9, 'nueve': 9, 'décimo': 10, 'diez': 10, 'once': 11, 'doce': 12, 'trece': 13, 'catorce': 14,
     'quince': 15, 'dieciséis': 16, 'diecisiete': 17, 'dieciocho': 18, 'diecinueve': 19, 'veinte': 20, 'veintiuno': 21, 'veintidós': 22, 'veintitrés': 23,
     'veinticuatro': 24, 'veinticinco': 25, 'veintiséis': 26, 'veintisiete': 27, 'veintiocho': 28, 'veintinueve': 29,
     'treinta': 30, 'cuarenta': 40, 'cincuenta': 50, 'sesenta': 60, 'setenta': 70, 'ochenta': 80, 'noventa': 90, 'cien': 100}


def descarga(url, acepta='application/xml', intentos=4):
    for k in range(intentos):
        try:
            r = urllib.request.Request(url, headers={'Accept': acepta, 'User-Agent': 'Mozilla/5.0 (oraculoauxiliar)'})
            return urllib.request.urlopen(r, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (k + 1))
        except OSError:
            time.sleep(3 * (k + 1))
    raise RuntimeError('No se pudo descargar ' + url)


def num_articulo(titulo):
    """'Artículo 32 bis' → '32bis'; 'Artículo treinta y seis' → '36'; None si no es un artículo."""
    m = re.match(r'Art(?:[íi]culo|\.)?\s+(.*)', titulo.strip(), re.I)
    if not m:
        return None
    r = m.group(1).lower().rstrip('.')
    d = re.match(r'(\d+)(?:\.º|º)?\s*(bis|ter|quater|quinquies|sexies|septies|octies)?', r)
    if d:
        return d.group(1) + (d.group(2) or '')
    n = 0
    for w in r.replace('.', ' ').split():
        if w == 'y':
            continue
        if w not in U:
            break
        n += U[w]
    return str(n) if n else None


def articulos(ley, refrescar=False):
    """{número: {titulo, parrafos, desde}} con la última versión que ya está en vigor. «ley» es la entrada de data/leyes.json."""
    if 'norma' in ley:
        a = json.loads((CACHE.parent/'data'/'normas'/f"{ley['norma']}.json").read_text(encoding='utf-8'))
        return {n: x | {'desde': ley['desde'], 'bloque': None} for n, x in a.items()}
    boe = ley['boe']
    CACHE.mkdir(exist_ok=True)
    f = CACHE / (boe + '.xml')
    if refrescar or not f.exists():
        f.write_bytes(descarga(f'{API}{boe}/texto'))
    hoy, out = datetime.date.today().strftime('%Y%m%d'), {}
    fecha = lambda v: v.get('fecha_vigencia') or v.get('fecha_publicacion') or '0'
    for b in ET.parse(f).getroot().iter('bloque'):
        n = num_articulo(b.get('titulo') or '') if b.get('tipo') == 'precepto' else None
        vs = [v for v in b.findall('version') if fecha(v) <= hoy]
        if not n or not vs or n in out:
            continue
        v = max(vs, key=fecha)
        ps = [re.sub(r'\s+', ' ', ''.join(p.itertext())).strip() for p in v if p.tag == 'p' and 'nota' not in (p.get('class') or '')]
        ps = [p for p in ps if p]
        if ps:
            out[n] = {'titulo': ps[0], 'parrafos': ps[1:], 'desde': fecha(v), 'bloque': b.get('id')}
    return out


normaliza = lambda s: re.sub(r'\s+', ' ', s.replace('\xa0', ' ')).strip().lower()
texto = lambda a: ' '.join([a['titulo']] + a['parrafos'])
