"""Génère les fichiers audio des phrases à répéter (onglet « Répéter »).

Usage (une seule fois pour l'environnement, puis à chaque ajout de phrases) :
    python3 -m venv /tmp/tts && /tmp/tts/bin/pip install kokoro-onnx soundfile
    /tmp/tts/bin/python tools/audio.py        # crée seulement les fichiers manquants
    node bump.mjs                             # ajoute les nouveaux mp3 au cache hors ligne

Voix : Kokoro (modèle open source, licence Apache 2.0), voix « af_heart » (anglais américain).
Les fichiers sont nommés d'après un hachage FNV-1a de la phrase anglaise : audio/<hash>.mp3,
le même calcul que la fonction oralHash() de index.html. Ffmpeg est nécessaire pour le mp3.
"""
import os, re, subprocess, sys, tempfile, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE, LANG, SPEED = 'af_heart', 'en-us', 0.95
MODEL_URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'
CACHE = os.path.expanduser('~/.cache/kokoro')


def fnv1a(s):
    h = 0x811c9dc5
    for b in s.encode('utf-8'):
        h = ((h ^ b) * 0x01000193) & 0xffffffff
    return format(h, '08x')


def sentences():
    html = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    for name in ('ORAL_TEXT', 'TRAD_TEXT'):  # phrases de « Répéter » et références de « Traduire »
        block = re.search(r'const ' + name + r' = `(.*?)`;', html, re.S).group(1)
        for line in block.strip().split('\n'):
            line = line.strip()
            if line and not line.startswith('@'):
                yield line.split('|')[0].strip()


def main():
    out = os.path.join(ROOT, 'audio')
    os.makedirs(out, exist_ok=True)
    todo = [s for s in dict.fromkeys(sentences()) if not os.path.exists(os.path.join(out, fnv1a(s) + '.mp3'))]
    print(len(todo), 'fichier(s) à créer')
    if not todo:
        return
    os.makedirs(CACHE, exist_ok=True)
    files = {}
    for name, remote in (('model', 'kokoro-v1.0.onnx'), ('voices', 'voices-v1.0.bin')):
        path = os.path.join(CACHE, remote)
        if not os.path.exists(path):
            print('téléchargement de', remote)
            urllib.request.urlretrieve(MODEL_URL + remote, path)
        files[name] = path
    import soundfile as sf
    from kokoro_onnx import Kokoro
    k = Kokoro(files['model'], files['voices'])
    for s in todo:
        samples, rate = k.create(s, voice=VOICE, speed=SPEED, lang=LANG)
        with tempfile.NamedTemporaryFile(suffix='.wav') as tmp:
            sf.write(tmp.name, samples, rate)
            dest = os.path.join(out, fnv1a(s) + '.mp3')
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', tmp.name,
                            '-af', 'silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,adelay=150',
                            '-ac', '1', '-b:a', '64k', dest], check=True)
        print(fnv1a(s), s)


if __name__ == '__main__':
    sys.exit(main())
