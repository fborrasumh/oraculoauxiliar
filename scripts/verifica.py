"""Contraste automático: la cita de cada pregunta tiene que seguir, literal, en el texto vigente del BOE.
Uso: python3 scripts/verifica.py [--refrescar]   → escribe data/banco.json solo con lo que pasa e informa del resto."""
import datetime, json, pathlib, re, sys
from leyes import articulos, normaliza, texto

R = pathlib.Path(__file__).resolve().parent.parent
LEYES = json.loads((R/'data'/'leyes.json').read_text(encoding='utf-8'))
TEMAS = {t['id'] for t in json.loads((R/'data'/'temas.json').read_text(encoding='utf-8'))}


def lee():
    for i, l in enumerate((R/'data'/'banco_fuente.txt').read_text(encoding='utf-8').splitlines(), 1):
        if l and l[0] != '#':
            yield i, l.split('|')


def main():
    refrescar, cache, ok, mal, vistos = '--refrescar' in sys.argv, {}, [], [], set()
    for i, p in lee():
        if len(p) != 8:
            mal.append((i, 'no tiene 8 campos', '')); continue
        tema, ref, preg, *ops, cita = p
        ley, art = ref.split(':')
        if ley not in cache:
            cache[ley] = articulos(LEYES[ley]['boe'], refrescar)
        a = cache[ley].get(art)
        fallo = ('tema desconocido' if tema not in TEMAS else 'artículo inexistente' if not a
                 else 'la cita ya no está en el artículo' if normaliza(cita) not in normaliza(texto(a))
                 else 'opciones repetidas' if len({normaliza(o) for o in ops}) != 4
                 else 'pregunta repetida' if normaliza(preg) in vistos else None)
        if fallo:
            mal.append((i, fallo, f'{ref} · {preg}')); continue
        vistos.add(normaliza(preg))
        ok.append({'id': 'q-' + re.sub(r'\W', '', f'{ley}{art}') + '-' + format(sum(ord(c) * (k + 1) for k, c in enumerate(preg)) % 99991, 'x'),
                   'tema': tema, 'ley': ley, 'art': art, 'enunciado': preg, 'opciones': ops, 'correcta': 1, 'cita': cita, 'desde': a['desde']})
    ids = [q['id'] for q in ok]
    assert len(ids) == len(set(ids)), 'identificadores repetidos'
    (R/'data'/'banco.json').write_text(json.dumps({'contrastado': datetime.date.today().isoformat(), 'preguntas': ok}, ensure_ascii=False, indent=0), encoding='utf-8')
    print(f'{len(ok)} preguntas contrastadas, {len(mal)} apartadas')
    for i, f, t in mal:
        print(f'- línea {i}: {f} — {t}')
    return len(mal)


if __name__ == '__main__':
    main()
