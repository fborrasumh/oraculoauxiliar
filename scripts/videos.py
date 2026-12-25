"""Vídeo con voz y subtítulos de cada tema con guion (data/explica). Solo rehace los que han cambiado.

Uso: python3 scripts/videos.py CARPETA [tema …]
CARPETA/indice.json guarda la huella de cada vídeo. Voz: Piper, libre y sin clave (es_ES-davefx-medium, CC0).
Necesita: pip install piper-tts · npm install playwright · ffmpeg (o pip install imageio-ffmpeg).
"""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, wave
R = pathlib.Path(__file__).resolve().parent.parent
VOZ, VERSION, PAUSA, FIN = 'es_ES-davefx-medium', '1', .3, .8        # segundos tras cada tramo y tras cada diapositiva
VOCES = pathlib.Path(os.environ.get('VOCES', R/'.voces'))


def huella(tema):
    h = hashlib.sha256((VOZ + VERSION).encode())
    for f in (f'data/explica/{tema}.json', 'src/presentacion.html', 'scripts/capturas.js'):
        h.update((R/f).read_bytes())
    return h.hexdigest()[:16]


def ffmpeg():
    if shutil.which('ffmpeg'):
        return 'ffmpeg'
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def hms(t):
    return f'{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{t % 60:06.3f}'


def trozos(texto, maximo=84):
    out = []
    for frase in re.split(r'(?<=[.?!])\s+', texto):
        actual = ''
        for p in frase.split():
            if actual and len(actual) + len(p) + 1 > maximo:
                out.append(actual); actual = p
            else:
                actual = f'{actual} {p}'.strip()
        out.append(actual)
    return out


def video(tema, sale, voz):
    g = json.loads((R/f'data/explica/{tema}.json').read_text(encoding='utf-8'))
    plan, tramos = [], []
    for i, d in enumerate(g['diapos']):
        for k, texto in enumerate(d.get('voz', [])):
            plan.append([i, k, len(d['voz']) == 1]); tramos.append((texto, PAUSA + (FIN if k == len(d['voz']) - 1 else 0)))
    with tempfile.TemporaryDirectory() as tmp:
        tmp, t, subs, lista = pathlib.Path(tmp), 0.0, ['WEBVTT\n'], []
        caps = subprocess.Popen(['node', str(R/'scripts/capturas.js'), str(R/f'presentaciones/{tema}.html'), str(tmp), json.dumps(plan)])
        with wave.open(str(tmp/'voz.wav'), 'wb') as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(voz.config.sample_rate)
            for n, (texto, pausa) in enumerate(tramos):
                pcm = b''.join(c.audio_int16_bytes for c in voz.synthesize(texto))
                hz = voz.config.sample_rate
                habla = len(pcm) / 2 / hz
                w.writeframes(pcm + b'\0\0' * int(pausa * hz))
                dur, t0, ts = habla + int(pausa * hz) / hz, t, trozos(texto)
                for x in ts:
                    fin = t0 + habla * len(x) / sum(map(len, ts))
                    subs.append(f'{hms(t0)} --> {hms(fin)}\n{x}\n'); t0 = fin
                lista.append(f"file '{n:03d}.png'\nduration {dur:.4f}"); t += dur
        if caps.wait():
            sys.exit(f'{tema}: fallaron las capturas')
        (tmp/'l.txt').write_text('\n'.join(lista) + f"\nfile '{len(tramos) - 1:03d}.png'\n")
        (sale/f'{tema}.vtt').write_text('\n'.join(subs), encoding='utf-8')
        subprocess.run([ffmpeg(), '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', str(tmp/'l.txt'), '-i', str(tmp/'voz.wav'), '-i', str(sale/f'{tema}.vtt'),
                        '-map', '0:v', '-map', '1:a', '-map', '2:s', '-vf', 'fps=25,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '22', '-tune', 'stillimage',
                        '-af', 'loudnorm=I=-16:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '96k', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=spa', '-t', f'{t:.3f}', '-movflags', '+faststart', str(tmp/'v.mp4')], check=True)
        shutil.move(tmp/'v.mp4', sale/f'{tema}.mp4')
    return round(t)


if __name__ == '__main__':
    sale = pathlib.Path(sys.argv[1]); sale.mkdir(parents=True, exist_ok=True)
    estado = json.loads((R/'data/explica_estado.json').read_text(encoding='utf-8'))
    indice = json.loads((sale/'indice.json').read_text()) if (sale/'indice.json').exists() else {}
    hechos = [t for t in indice if t in estado and not estado[t]['revisar']]      # un tema por revisar no ofrece vídeo
    faltan = [t for t in estado if not estado[t]['revisar'] and indice.get(t, {}).get('huella') != huella(t) and (len(sys.argv) < 3 or t in sys.argv[2:])]
    nuevo = {t: indice[t] for t in hechos}
    if faltan:
        from piper_tts import PiperVoice
        VOCES.mkdir(exist_ok=True)
        if not (VOCES/f'{VOZ}.onnx').exists():
            subprocess.run([sys.executable, '-m', 'piper_tts.download_voices', VOZ, '--download-dir', str(VOCES)], check=True)
        voz = PiperVoice.load(str(VOCES/f'{VOZ}.onnx'))
        for t in faltan:
            nuevo[t] = {'huella': huella(t), 'segundos': video(t, sale, voz)}
            print(f"{t}: {nuevo[t]['segundos']} s", flush=True)
    (sale/'indice.json').write_text(json.dumps(nuevo, indent=1))
    print(f'{len(faltan)} vídeos nuevos · {len(nuevo)} disponibles')
