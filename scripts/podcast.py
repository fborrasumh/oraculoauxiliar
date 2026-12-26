"""Pódcast a dos voces de cada tema, desde data/podcast/<tema>.txt. Solo rehace los episodios que han cambiado.

Guion: una línea por intervención. N = Nuria pregunta · D = David explica · P [segundos] = silencio (P 4: para pensar la respuesta)
· C LEY artículo cita = cita literal que respalda lo dicho; no se lee.
Uso: python3 scripts/podcast.py CARPETA [--parte 1/4] [tema …]   fabrica los audios (y podcast-1.json con la huella de cada uno)
     python3 scripts/podcast.py CARPETA --canal                  une las partes: podcast.json (web) y podcast.xml (canal RSS)
     python3 scripts/podcast.py --revisa                         comprueba formato y citas, sin fabricar nada
Voz: Kokoro, libre y sin clave (Apache 2.0; ef_dora y em_alex). Necesita: pip install kokoro-onnx · ffmpeg (o pip install imageio-ffmpeg).
"""
import datetime, email.utils, hashlib, html, json, os, pathlib, re, subprocess, sys, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from presentaciones import plano
from videos import ffmpeg
R = pathlib.Path(__file__).resolve().parent.parent
VOCES = pathlib.Path(os.environ.get('VOCES', R/'.voces'))
VOZ, VERSION, HZ = {'N': 'ef_dora', 'D': 'em_alex'}, '1', 24000
WEB = 'https://fborrasumh.github.io/oraculoauxiliar/'
MODELO = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
FICHEROS = {'kokoro-v1.0.onnx': '7d5df8ecf7d4b1878015a32686053fd0eebe2bc377234608764cc0ef3636a6c5', 'voices-v1.0.bin': 'bca610b8308e8d99f32e6fe4197e7ec01679264efed0cac9140fe9c29f1fbf7d'}
PRON = {'BUSCARV': 'buscar uve', 'La función SI ': 'La función sí ', 'DIV': 'div', 'POP': 'pop', 'Teams': 'Tims', 'Access': 'Ácses', 'cookies': 'cuquis', 'ransomware': 'ránsomuer', 'phishing': 'físhing',
        'byte': 'bait', 'desktop': 'désctop', 'Desktop': 'Désctop',
        'ChatGPT': 'Chat ge pe té', 'OpenAI': 'Open ei ai', 'Gemini': 'Yéminai', 'Copilot': 'Copáilot', 'NotebookLM': 'Nóutbuc ele eme', 'prompt': 'prómpt', 'DNI': 'de ene i', 'BOUMH': 'boletín oficial de la u eme hache', 'UMH': 'u eme hache'}     # se escribe bien en el guion y se pronuncia así
lee = lambda p: json.loads((R/p).read_text(encoding='utf-8'))
titulo = lambda t: lee(f'data/explica/{t}.json')['diapos'][0]['titulo']


def guion(tema):
    """Líneas del episodio, con la entrada y la despedida comunes."""
    ls = [l for l in (R/f'data/podcast/{tema}.txt').read_text(encoding='utf-8').splitlines() if l.strip()]
    return [f'N Hola, esto es Oráculo Auxiliar. El tema de hoy: {titulo(tema)}.', 'D Estas voces y este guion están hechos con inteligencia artificial. Si conduces, no tienes que mirar ni apuntar nada.', 'P',
            *ls, 'P', 'D Cuando aparques, tienes las preguntas de este tema en la web.', 'N ¡Buen viaje!']


def revisa():
    arts = {(l['ley'], a['n']): plano(' '.join(a['p'])) for f in (R/'data/textos').glob('*.json') for l in json.loads(f.read_text(encoding='utf-8')) for a in l['arts']}
    malos = {}
    for tema in lee('data/explica_estado.json'):
        if not (R/f'data/podcast/{tema}.txt').exists():
            continue
        for l in guion(tema):
            if not re.fullmatch(r'[ND] .+|P( \d+)?|C \S+ \S+ .+', l):
                sys.exit(f'{tema}: línea no válida: {l[:80]}')
            if l[0] == 'C':
                _, ley, n, cita = l.split(' ', 3)
                if plano(cita) not in arts.get((ley, n), ''):
                    malos.setdefault(tema, []).append(f'{ley} art. {n}: la cita ya no figura («{cita[:60]}…»)')
    return malos


def activos():
    """Temas con episodio, en el orden del temario. Si la explicación o una cita está por revisar, no hay audio."""
    malos, estado = revisa(), lee('data/explica_estado.json')
    orden = [x['id'] for x in lee('data/temas.json')['temas']] if isinstance(lee('data/temas.json'), dict) else [x['id'] for x in lee('data/temas.json')]
    return [t for t in orden if (R/f'data/podcast/{t}.txt').exists() and not estado[t]['revisar'] and t not in malos]


def dicho(l):
    for a, b in PRON.items():
        l = l.replace(a, b)
    return l


def huella(tema):
    return hashlib.sha256((VERSION + json.dumps(VOZ) + '\n'.join(dicho(l) for l in guion(tema) if l[0] != 'C')).encode()).hexdigest()[:16]


def modelo():
    VOCES.mkdir(exist_ok=True)
    for f, suma in FICHEROS.items():
        if not (VOCES/f).exists():
            urllib.request.urlretrieve(MODELO + f, VOCES/f)
        if hashlib.sha256((VOCES/f).read_bytes()).hexdigest() != suma:
            (VOCES/f).unlink(); sys.exit(f'{f}: la descarga no coincide con la esperada')
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    op = ort.SessionOptions(); op.intra_op_num_threads = int(os.environ.get('HILOS', os.cpu_count() or 2))     # HILOS: para repartir el procesador entre varias partes
    mod, voces = (str(VOCES/f) for f in FICHEROS)
    return Kokoro.from_session(ort.InferenceSession(mod, op, providers=['CPUExecutionProvider']), voces)


def audio(tema, sale, k):
    import numpy as np
    silencio, partes = lambda s: np.zeros(int(s * HZ), 'f4'), []
    for l in guion(tema):
        if l[0] == 'P':
            partes.append(silencio(float(l[2:] or .6)))
        elif l[0] in VOZ:
            a = k.create(dicho(l)[2:], voice=VOZ[l[0]], speed=1.0, lang='es')[0].astype('f4')
            i = np.flatnonzero(np.abs(a) > .01); a = a[max(0, i[0] - 400):i[-1] + 1500]      # sin silencios sobrantes
            partes += [a * (.09 / np.sqrt((a[np.abs(a) > .01] ** 2).mean())), silencio(.32)]     # las dos voces, al mismo volumen
    a = np.clip(np.concatenate(partes), -1, 1)
    subprocess.run([ffmpeg(), '-y', '-v', 'error', '-f', 'f32le', '-ar', str(HZ), '-ac', '1', '-i', '-', '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', '44100', '-b:a', '64k',
                    '-metadata', f'title={titulo(tema)}', '-metadata', 'artist=OráculoAuxiliar (voces generadas con IA)', '-metadata', 'album=OráculoAuxiliar: el pódcast', str(sale/f'{tema}.mp3')], input=a.tobytes(), check=True)
    return round(len(a) / HZ)


def canal(sale):
    hechos = {t: v for f in sorted(sale.glob('podcast-*.json')) for t, v in json.loads(f.read_text()).items()}
    x = lambda s: html.escape(str(s))
    lista = [{'tema': t, 'titulo': titulo(t), 'sub': lee(f'data/explica/{t}.json')['diapos'][0].get('sub', ''), **hechos[t]} for t in activos() if t in hechos]
    (sale/'podcast.json').write_text(json.dumps(lista, ensure_ascii=False, indent=1), encoding='utf-8')
    items = ''.join(f'''<item><title>{x(e['titulo'])}</title><description>{x(e['sub'])}. Voces y guion generados con IA, sin revisar por una persona experta. No sustituye a la norma.</description>
<link>{WEB}presentaciones/{e['tema']}.html</link><guid isPermaLink="false">oraculoauxiliar-{e['tema']}-{e['huella']}</guid><pubDate>{email.utils.format_datetime(datetime.datetime.fromisoformat(e['fecha']))}</pubDate>
<enclosure url="{WEB}videos/{e['tema']}.mp3" length="{e['bytes']}" type="audio/mpeg"/><itunes:duration>{e['segundos']}</itunes:duration><itunes:episode>{n}</itunes:episode></item>
''' for n, e in enumerate(lista, 1))
    (sale/'podcast.xml').write_text(f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom"><channel>
<title>OráculoAuxiliar: el pódcast</title><link>{WEB}podcast.html</link><atom:link href="{WEB}videos/podcast.xml" rel="self" type="application/rss+xml"/><language>es-es</language>
<description>Los temas de auxiliar administrativo, conversados. Nuria pregunta y David explica, con casos, trucos y preguntas para responder en voz alta. Voces y guion generados con IA.</description>
<itunes:author>Fernando Borrás Rocher</itunes:author><itunes:image href="{WEB}icons/podcast.png"/><itunes:category text="Education"/><itunes:explicit>false</itunes:explicit><itunes:type>serial</itunes:type>
{items}</channel></rss>
''', encoding='utf-8')
    print(f'Canal: {len(lista)} episodios · {sum(e["segundos"] for e in lista) // 60} minutos')


if __name__ == '__main__':
    arg = sys.argv[1:]
    if arg == ['--revisa']:
        malos = revisa()
        for t, m in malos.items():
            print(f'- Pódcast «{t}»: ' + '; '.join(m))
        print(f'{len(activos())} episodios con las citas en orden'); sys.exit()
    sale = pathlib.Path(arg.pop(0)); sale.mkdir(parents=True, exist_ok=True)
    if arg == ['--canal']:
        canal(sale); sys.exit()
    k, n = map(int, arg[1].split('/')) if arg[:1] == ['--parte'] else (1, 1)
    pide = arg[2:] if arg[:1] == ['--parte'] else arg
    ind = sale/f'podcast-{k}.json'
    viejo = json.loads(ind.read_text()) if ind.exists() else {}
    mios = [t for t in activos() if int(hashlib.sha256(t.encode()).hexdigest(), 16) % n == k - 1 and (not pide or t in pide)]      # el reparto no cambia al añadir temas
    nuevo, voz = {t: v for t, v in viejo.items() if (R/f'data/podcast/{t}.txt').exists()}, None
    hechos = 0
    for t in mios:
        if viejo.get(t, {}).get('huella') == huella(t):
            continue
        voz = voz or modelo()
        s = audio(t, sale, voz); hechos += 1
        nuevo[t] = {'huella': huella(t), 'segundos': s, 'bytes': (sale/f'{t}.mp3').stat().st_size, 'fecha': datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')}
        ind.write_text(json.dumps(nuevo, indent=1)); print(f'{t}: {s} s', flush=True)
    ind.write_text(json.dumps(nuevo, indent=1))
    print(f'Parte {k}/{n}: {hechos} episodios nuevos · {len(nuevo)} disponibles')
