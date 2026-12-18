"""Local bilingual voice provider for the Jarvis speak bar."""
import json
import re
import signal
import subprocess
import sys
from pathlib import Path

HE = re.compile('[א-ת]')
MARK = re.compile('[\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c7]')
WORD = re.compile('[א-ת\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c7]+')
TOKEN = re.compile(r"[a-zA-Z0-9]+(?:[./_'-][a-zA-Z0-9]+)*(?:\+\+|#)?|[א-ת\u05b0-\u05bd\u05bf\u05c1\u05c2\u05c7]+|.", re.S)
TERMS = json.loads(Path(__file__).with_name("terms.json").read_text(encoding="utf-8"))
SAY = "/usr/bin/say"


def point(text):
    if not HE.search(text):
        return text
    import nakdimon
    original = iter(WORD.findall(text))
    plain = MARK.sub("", text)
    dotted = nakdimon.diacritize(plain)
    if MARK.sub("", dotted) != plain:
        raise ValueError("Nikud model changed source spelling")

    def restore(match):
        word = next(original)
        return word if MARK.search(word) else match.group()
    return WORD.sub(restore, dotted)


def english(word):
    if word.lower() in TERMS:
        return TERMS[word.lower()]
    if re.fullmatch('[A-Z]{2,5}', word):
        return " ".join(word)
    return re.sub('([a-z])([A-Z])', r'\1 \2', word.replace('_', ' '))


def plan(text):
    text = re.sub(r'https?://\S+|\[\[|\]\]|[\x60*]', ' ', text)
    text = re.sub(r'([א-ת])[-־]?([a-zA-Z])', r'\1־\2', text)
    text = " ".join(text.split())
    try:
        text = point(text)
    except Exception as exc:
        print("Nikud unavailable:", type(exc).__name__, file=sys.stderr)
    runs = []
    lang = None
    buf = ""
    for word in TOKEN.findall(text):
        target = None
        if HE.search(word):
            target = "he"
        elif re.search("[a-zA-Z]", word):
            target = "en"
            word = english(word)
        elif word == "־":
            word = " "
        if target and lang and target != lang:
            runs.append((lang, buf.strip()))
            buf = ""
        lang = target or lang
        buf += word
    if buf.strip():
        runs.append((lang or "he", buf.strip()))
    return runs


def voices(listing):
    result = {}
    for line in listing.splitlines():
        m = re.match(r'^\s*(.+?)\s+(he_IL|en_US|en_GB)\s+', line)
        if m:
            name, locale = m.groups()
            lang = locale[:2]
            score = (bool(re.search("premium|enhanced", name, re.I)),
                     name.startswith(("Carmit", "Samantha", "Daniel")), locale == 'en_US')
            result[lang] = max(result.get(lang, ((), "")), (score, name))
    if not {"he", "en"} <= result.keys():
        raise SystemExit("Download Hebrew (Israel) and English voices under Accessibility > Read & Speak.")
    return {k: v[1] for k, v in result.items()}


def speak(runs, selected):
    child = None

    def stop(*_):
        if child and child.poll() is None:
            child.terminate()
        raise SystemExit(143)

    signal.signal(signal.SIGTERM, stop)
    for lang, text in runs:
        child = subprocess.Popen([SAY, "-v", selected[lang]], stdin=subprocess.PIPE)
        child.communicate(text.encode("utf-8"))
        if child.returncode:
            raise SystemExit(child.returncode)


if __name__ == "__main__":
    if sys.argv[1:] == ["--check"]:
        sample = point("שלום עולם")
        if not MARK.search(sample):
            raise SystemExit("Nikud model failed")
        print(sample, voices(subprocess.check_output([SAY, "-v", "?"], text=True)))
    else:
        runs = plan(sys.stdin.read()[:2000])
        if "--preview" in sys.argv:
            print(json.dumps(runs, ensure_ascii=False))
        else:
            speak(runs, voices(subprocess.check_output([SAY, "-v", "?"], text=True)))
