"""One local Blue v2 speaker per reply, including inline English."""
import os
import re
import signal
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / ".state" / "blue-v2"
sys.path.insert(0, str(HERE))
from speak import plan, MARK, HE

PREFIX = {"ה":"ha", "ב":"be", "מ":"mi", "ו":"ve", "ל":"le", "כ":"ke", "ש":"ʃe",
          "וה":"veha", "וב":"uve", "של":"ʃel"}
INITIALS = re.compile(r'(?<![A-Za-z])(?:[A-Z] ){1,6}[A-Z](?![A-Za-z])')


def phonemes(processor, text):
    runs = plan(text.replace('<',' ').replace('>',' '))
    parts = []
    for i, (lang, segment) in enumerate(runs):
        if lang == 'en':
            segment = INITIALS.sub(lambda m: m[0].replace(" ", ""), segment)
            ipa = processor._espeak(segment, 'en')
            if ipa == segment and re.search('[A-Za-z]', segment):
                raise RuntimeError('English IPA unavailable')
        else:
            # Renikud expects unpointed graphemes. Keep pointed prefix information
            # when the Latin term was split away from its Hebrew preposition.
            suffix = ''
            if i+1 < len(runs):
                head, _, tail = segment.rpartition(' ')
                plain = MARK.sub('', tail)
                if plain in PREFIX:
                    suffix = ' ' + PREFIX[plain]
                    if plain == 'ב' and 'ַ' in tail:
                        suffix = ' ba'
                    segment = head
            clean = MARK.sub('', segment)
            ipa = (processor.renikud.phonemize(clean) if clean else '') + suffix
        if ipa.strip():
            parts.append(ipa.strip())
    return ' '.join(parts)


def render(engine, style, text, dest):
    import numpy as np
    ipa = phonemes(engine.g2p, text)
    if not ipa:
        return False
    samples, _ = engine(ipa, lang='he' if HE.search(text) else 'en',
                        style=style, text_is_phonemes=True, total_step=7,
                        pace_blend=0.25, speed=1.0, cfg_scale=4.0)
    audio = np.asarray(samples).reshape(-1)
    if not np.isfinite(audio).all() or not audio.size or np.max(np.abs(audio)) < 0.001:
        raise RuntimeError("Empty or invalid speech")
    with wave.open(str(dest),'wb') as output:
        output.setparams((1,2,engine.sample_rate,0,'NONE','NONE'))
        output.writeframes((audio.clip(-1,1)*31000).astype('<i2').tobytes())
    return True


def main():
    import blue_onnx
    name = sys.argv[1]
    if name not in ('male1','female1'):
        raise SystemExit("Expected male1 or female1")
    os.chdir(DATA)
    engine = blue_onnx.load_text_to_speech(str(DATA))
    style = blue_onnx.load_voice_style([str(DATA/'voices'/(name+'.json'))])
    text = sys.stdin.read(2000).strip()
    if not text:
        return
    if len(sys.argv)==3:
        if not render(engine, style, text, sys.argv[2]):
            raise SystemExit("No speech")
        return
    player = None
    def stop(*_):
        if player and player.poll() is None:
            player.terminate()
        raise SystemExit(143)
    signal.signal(signal.SIGTERM, stop)
    with tempfile.TemporaryDirectory() as temp:
        file = Path(temp)/"reply.wav"
        if render(engine, style, text, file):
            player = subprocess.Popen(['/usr/bin/afplay',str(file)])
            if player.wait():
                raise SystemExit("Playback failed")


if __name__ == "__main__":
    main()
