"""Rastrea en el sumario diario del BOE (sección II.B) las plazas de auxiliar administrativo de las provincias de Alicante, Castellón y Valencia.
Uso: python3 scripts/convocatorias.py   → continúa desde la última fecha guardada en data/convocatorias.json."""
import datetime, html, json, pathlib, re, time, unicodedata
from leyes import descarga

R = pathlib.Path(__file__).resolve().parent.parent
F = R/'data'/'convocatorias.json'
MUN = json.loads((R/'data'/'municipios.json').read_text(encoding='utf-8'))
clave = lambda s: re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
PROV = {'03': r'Alicante|Alacant', '12': r'Castell[oó]n?', '46': r'Val[eè]ncia'}      # como las escribe el BOE
EN_TITULO = re.compile(r'\((' + '|'.join(PROV.values()) + r')(?:/[^)]*)?\)')


def provincia(t):
    """'03', '12' o '46' según el título del anuncio; None si es de otra provincia."""
    m = EN_TITULO.search(t)
    if m:
        return next(k for k, rx in PROV.items() if re.search(rx, m[0]))
    return next((k for k, rx in PROV.items() if re.search(r'\b(?:' + rx + r')\b(?! d(?!e la Plana))', t)), None)      # Diputaciones y capitales, sin paréntesis


ALIAS = {}
for m in MUN:
    for v in m['nombre'].split('/'):
        ALIAS[m['id'][:2], clave(v)] = m['id']
        if ', ' in v:
            a, b = v.split(', '); ALIAS[m['id'][:2], clave(b + a)] = m['id']
AUX = re.compile(r'\baux(?:iliar(?:es)?|\.)(?:[ -]+de)?[ -]+(?:administrativ|administraci[oó]n general|gesti[oó]n)|plazas? de auxiliar, perten', re.I)
NO = re.compile(r'biblioteca|ordenanza|edificio|inform[aá]tica|polic', re.I)


MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()


def iso(f):
    d, m, a = f.split(' de ')
    return f'{a}-{MESES.index(m.lower()) + 1:02}-{int(d):02}'


def anuncio(boe, fecha, titulo, xml):
    m = re.search(r'<texto>(.*?)</texto>', xml, re.S)
    if not m:
        return None
    x = re.sub(r'\s*\n\s*', '\n', html.unescape(re.sub(r'<[^>]+>', '\n', m.group(1))).replace('\xa0', ' '))
    ls = [l.strip() for l in x.split('\n') if AUX.search(l) and not NO.search(l.split('perten')[0])]
    if not ls:
        return None
    pr = provincia(titulo)
    org = re.sub(r'\s*' + EN_TITULO.pattern, '', re.sub(r'^Resolución de .*?, de(?:l| la| los)? ', '', titulo).split(', referente')[0])
    mun = None
    if org.startswith('Ayuntamiento'):
        c = re.sub(r'^Ayuntamiento de(l)? ', '', org).split(',')[0]
        mun = next((ALIAS[pr, clave(v)] for v in [c] + c.split('/') if (pr, clave(v)) in ALIAS), None)
    bop = re.findall(r'(?:' + PROV[pr] + r')»?[^\n]{0,15}n[uú]mero (\d+), de (?:fecha )?(\d+ de \w+ de \d{4})', x)
    return {'boe': boe, 'fecha': fecha, 'prov': pr, 'organismo': org, 'mun': mun, 'bop': [{'num': n, 'fecha': iso(f)} for n, f in bop], 'detalle': ls}


def dia(d):
    s = descarga('https://www.boe.es/datosabiertos/api/boe/sumario/' + d.strftime('%Y%m%d'), 'application/json')
    out = []
    def baja(o):
        if isinstance(o, dict):
            t = o.get('titulo', '')
            if 'identificador' in o and provincia(t) and re.search('convocatoria', t, re.I):
                out.append((o['identificador'], t))
            for v in o.values():
                baja(v)
        elif isinstance(o, list):
            for v in o:
                baja(v)
    if s:
        baja(json.loads(s))
    return out


def main():
    j = json.loads(F.read_text(encoding='utf-8'))
    d, hoy, vistos = datetime.date.fromisoformat(j['hasta']) + datetime.timedelta(1), datetime.date.today(), {a['boe'] for a in j['anuncios']}
    while d <= hoy:
        for boe, t in dia(d):
            if boe not in vistos:
                a = anuncio(boe, d.isoformat(), t, descarga('https://www.boe.es/diario_boe/xml.php?id=' + boe).decode('utf-8', 'replace'))
                if a:
                    j['anuncios'].append(a); print('+', a['organismo'])
        d += datetime.timedelta(1); time.sleep(.3)
    j['hasta'] = hoy.isoformat()
    j['anuncios'].sort(key=lambda a: a['fecha'], reverse=True)
    F.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(j['anuncios']), 'anuncios hasta', j['hasta'])


if __name__ == '__main__':
    main()
