"""Genera presentaciones/<tema>.html desde data/explica/<tema>.json. El mismo guion sirve para el vídeo (scripts/videos.py).

Cada cita del guion debe figurar literalmente en data/textos (texto vigente del BOE). Si la ley cambia:
la presentación se publica con un aviso y el tema sale en data/explica_estado.json como «revisar».
Uso: python3 scripts/presentaciones.py [--estricto]     (--estricto: termina con error si hay algo que revisar)
"""
import html, json, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parent.parent
lee = lambda p: json.loads((R/p).read_text(encoding='utf-8'))
e = lambda s: html.escape(str(s))
plano = lambda s: re.sub(r'\s+', ' ', s).strip()


ARTS = {}


def revisa(g):
    """Motivos por los que el guion necesita revisión (lista vacía: todo contrastado)."""
    if not ARTS:
        ARTS.update({(l['ley'], a['n']): a for f in (R/'data/textos').glob('*.json') for l in json.loads(f.read_text(encoding='utf-8')) for a in l['arts']})
    malo = []
    for d in g['diapos']:
        for ley, n, texto in d.get('citas', []):
            a = ARTS.get((ley, n))
            if not a or plano(texto) not in plano(' '.join(a['p'])):
                malo.append(f"{ley} art. {n}: la cita ya no figura («{texto[:60]}…»)")
            elif a['desde'] > g['revisado']:
                malo.append(f"{ley} art. {n}: redacción nueva desde {a['desde']}")
        if d['tipo'] != 'quiz' and len(d['voz']) not in (1, len(d.get('puntos', [])) + 1):
            sys.exit(f"{g['tema']}, «{d['titulo']}»: la voz necesita 1 tramo o uno por punto más la entrada")
    return sorted(set(malo))


def parte(ley, n, larga=False):
    """«art. 5», o «apartado 5» en los documentos sin artículos."""
    return f"{'apartado' if ley.get('parte') else 'artículo' if larga else 'art.'} {n}"


def enlace(ley, n):
    return ley['url'] if 'url' in ley else f"https://www.boe.es/buscar/act.php?id={ley['boe']}#a{n}"


def punto(d, p, k):
    t, a = d['tipo'], f'class="it" data-k="{k}"'
    if t == 'compara':
        return f"<section {a}><h3>{e(p['t'])}</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in p['l'])}</ul></section>"
    if t == 'tabla':
        return f"<div {a}><b>{e(p['t'])}</b><span>{e(p['d'])}</span><small>{e(p['a'])}</small></div>"
    ancho = ' style="grid-column:1/-1"' if p.get('ancho') else ''
    return f"<section {a}{ancho}><h3>{e(p['t'])}</h3><p>{e(p['d'])}</p></section>"


def diapo(d, i, leyes, banco):
    if d['tipo'] == 'portada':
        cuerpo = f"<p class='marca'>OráculoAuxiliar</p><h1>{e(d['titulo'])}</h1><p class='sub'>{e(d['sub'])}</p><p class='autor'>Fernando Borrás Rocher · Universidad Miguel Hernández de Elche</p>"
    elif d['tipo'] == 'quiz':
        cuerpo = f"<h2>{e(d['titulo'])}</h2><p class='texto'>Elige una opción y verás la respuesta.</p>"
        for n, qid in enumerate(d['preguntas']):
            q = banco[qid]
            giro = (sum(map(ord, qid)) + n) % len(q['opciones'])          # la correcta no sale siempre la primera
            ops = [(x, j == q['correcta'] - 1) for j, x in enumerate(q['opciones'])]
            ops = ops[giro:] + ops[:giro]
            sol = f"«{q['cita']}» ({leyes[q['ley']]['corto']}, {parte(leyes[q['ley']], q['art'])})" if 'cita' in q else f"Respuesta oficial del examen del Estado de {q['anio']}, pregunta {q['n']}."
            cuerpo += (f"<fieldset class='q'><legend>{e(q['enunciado'])}</legend>{''.join(f'<button type=button data-ok={int(ok)}>{e(x)}</button>' for x, ok in ops)}"
                       f"<p class='sol' role='status' hidden>{e(sol)}</p></fieldset>")
    else:
        cuerpo = f"<h2>{e(d['titulo'])}</h2>" + (f"<p class='texto'>{e(d['texto'])}</p>" if d.get('texto') else '')
        ps = d['puntos']
        cuerpo += f"<div class='g {d['tipo']} n{len(ps)}'>{''.join(punto(d, p, k) for k, p in enumerate(ps, 1))}</div>"
        cuerpo += f"<p class='ojo'><b>Ojo.</b> {e(d['ojo'])}</p>" if d.get('ojo') else ''
        cuerpo += f"<p class='nota'>{e(d['nota'])}</p>" if d.get('nota') else ''
    if d.get('voz') and d['tipo'] != 'portada':
        cuerpo += f"<details class='exp' open><summary>Explicación</summary><p>{e(' '.join(d['voz']))}</p></details>"
    if d.get('citas'):
        cuerpo += "<details class='exp ley'><summary>Dónde lo dice la ley</summary>" + ''.join(
            f"<p>«{e(t)}» <small>{e(leyes[l]['corto'])}, <a target=_blank rel=noopener href='{e(enlace(leyes[l], n))}'>{e(parte(leyes[l], n))}</a></small></p>" for l, n, t in d['citas']) + '</details>'
    return f"<article class='d {d['tipo']}-d' id='d{i}' aria-label='{e(d['titulo'])}'>{cuerpo}</article>"


def genera():
    leyes, temas = lee('data/leyes.json'), {t['id']: t for t in lee('data/temas.json')}
    banco = {q['id']: q for q in lee('data/banco.json')['preguntas']} | {'age-' + q['id']: q for q in lee('data/age/banco.json')['preguntas']}   # propias y oficiales del Estado
    plantilla = (R/'src/presentacion.html').read_text(encoding='utf-8')
    sale, estado = R/'presentaciones', {}
    sale.mkdir(exist_ok=True)
    for f in sorted((R/'data/explica').glob('*.json')):
        g = json.loads(f.read_text(encoding='utf-8'))
        t = temas[g['tema']]
        assert f.stem == g['tema'], f
        malo = revisa(g)
        estado[f.stem] = {'diapos': len(g['diapos']), 'revisar': malo}
        aviso = "<p class='aviso'>La ley ha cambiado desde que se preparó este tema. Está pendiente de revisión: comprueba el texto vigente en la app.</p>" if malo else ''
        con = any(d.get('citas') for d in g['diapos'])
        propias = any('norma' in leyes[c[0]] for d in g['diapos'] for c in d.get('citas', []))
        pie = f"El programa comprueba que las citas figuran en {'el texto oficial de cada norma' if propias else 'el texto del BOE'}. Contrastado el {g['revisado'][6:]}/{g['revisado'][4:6]}/{g['revisado'][:4]}." if con else 'Este tema es de elaboración propia: no tiene citas legales que el programa pueda comprobar.'
        v = {'TITULO': e(t['nombre']), 'TEMA': f.stem, 'AVISO': aviso, 'PIE': e(pie),
             'DIAPOS': '\n'.join(diapo(d, i, leyes, banco) for i, d in enumerate(g['diapos'], 1))}
        out = plantilla
        for k, x in v.items():
            out = out.replace('{{' + k + '}}', x)
        (sale/f'{f.stem}.html').write_text(out, encoding='utf-8')
    (R/'data/explica_estado.json').write_text(json.dumps(estado, ensure_ascii=False, indent=1), encoding='utf-8')
    return estado, len(temas)


if __name__ == '__main__':
    estado, total = genera()
    mal = {k: x['revisar'] for k, x in estado.items() if x['revisar']}
    print(f'{len(estado)} de {total} temas con presentación · {len(mal)} por revisar')
    for k, x in mal.items():
        print(f'- {k}: ' + '; '.join(x))
    if mal and '--estricto' in sys.argv:
        sys.exit(1)
