#!/usr/bin/env python3
"""Monta index.html (un solo fichero, con los bancos dentro) a partir de src/ y data/.  Uso: python3 build.py"""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent
lee = lambda p: (R/p).read_text(encoding='utf-8')
dato = lambda n: json.loads(lee(f'data/{n}.json'))
temarios, age_cfg, AGE = dato('temarios'), dato('age/config'), {t['id']: t['comunes'] for t in dato('temarios')['age']['temas']}

# El tema «procedimiento» del examen del Estado agrupa cinco temas comunes: se afina por palabras del enunciado
FINO = [('lpac-recursos', r'recurso|revisión de oficio|lesividad|vía administrativa'), ('lpac-interesados', r'interesad[oa]s? en|representa|identifica|firma|capacidad de obrar'),
        ('lrjsp', r'40/2015|delegaci|avocaci|órgano colegiado|órganos colegiados|encomienda|abstenci|recusaci|suplencia|convenio'),
        ('lpac-actos', r'plazo|notifica|nul[oa]s?|anulab|motivad|silencio|registro|acto administrativo|actos administrativos|eficacia')]


def comunes(q):
    c = AGE.get(q['tema'], [])
    if len(c) < 2:
        return c
    if q['tema'] == 'b1-03':   # Cortes y Defensor del Pueblo
        return ['ce-corona' if re.search('defensor', q['enunciado'], re.I) else 'ce-cortes']
    return [next((k for k, rx in FINO if re.search(rx, q['enunciado'], re.I)), 'lpac-procedimiento')]


banco_age = dato('age/banco')['preguntas']
oficiales = [{'id': 'age-' + q['id'], 'temas': comunes(q), 'enunciado': q['enunciado'], 'opciones': q['opciones'], 'correcta': q['correcta'],
              'origen': {'tipo': 'age', 'anio': q['anio'], 'n': q['n'], 'prov': q.get('plantilla') == 'provisional'}, 'tof': q['tema'], 'bof': {'b1': 0, 'psico': 1, 'b2': 2}[q['bloque']]}
             for q in banco_age if q['correcta'] and not q['anulada'] and not q['imagen'] and not q.get('contexto') and len(q['opciones']) == 4 and comunes(q)]
banco = dato('banco')
propias = [{'id': q['id'], 'temas': [q['tema']], 'enunciado': q['enunciado'], 'opciones': q['opciones'], 'correcta': 1,
            'origen': {'tipo': 'ley', 'ley': q['ley'], 'art': q['art'], 'cita': q['cita']}} for q in banco['preguntas']]
import sys
sys.path.insert(0, str(R/'scripts'))
from presentaciones import genera
explica, _ = genera()
datos = {'explica': {k: x['diapos'] for k, x in explica.items()}, 'temas': dato('temas'), 'leyes': dato('leyes'), 'temarios': temarios, 'municipios': dato('municipios'), 'conv': dato('convocatorias'), 'contrastado': banco['contrastado'],
         'preguntas': propias + oficiales, 'recuentosAge': [{'anio': q['anio'], 'bloque': q['bloque'], 'tema': q['tema'], 'reserva': q['reserva']} for q in banco_age]}
js = "const APP='oraculoauxiliar';\nconst t=(s,...a)=>s.replace(/\\{(\\d)\\}/g,(_,i)=>a[i]??'');\n" + ''.join(lee('src/' + f) + '\n' for f in
     ['forja/00-utils.js', 'forja/10-persist.js', 'forja/20-providers.js', 'nucleo.js']) + 'const D=' + json.dumps(datos, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';\n' + lee('src/app.js')
assert '</script' not in js
csp = ("default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; img-src 'self' data: blob:; "
       "connect-src 'self' https://api.openai.com https://generativelanguage.googleapis.com https://api.anthropic.com; media-src 'self'; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'")
html = lee('src/index.html')
for k, v in {'CSP': csp, 'CSS': lee('src/forja/forja-base.css') + lee('src/app.css'), 'ICONOS': lee('src/forja/icons.svg'), 'JS': js}.items():
    html = html.replace('{{' + k + '}}', v, 1)
(R/'index.html').write_text(html, encoding='utf-8')
print(f'index.html: {len(html) // 1024} KB · {len(propias)} preguntas contrastadas con la ley · {len(oficiales)} oficiales del Estado · {len(explica)} temas con presentación')
