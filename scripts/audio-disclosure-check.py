#!/usr/bin/env python3
# Guard: detect spoken Chinese AI-generated disclosure in audio teasers.
# User red line: English disclosure tolerable, Chinese disclosure NOT allowed.
import glob
import json
import os
import subprocess
import sys
import tempfile
import wave

os.environ.setdefault("VOSK_LOG_LEVEL", "-1")
try:  # silence kaldi logs before model load
    from vosk import SetLogLevel
    SetLogLevel(-1)
except Exception:  # noqa: BLE001
    pass

MODEL_DIR = os.path.expanduser("~/.cache/vosk/vosk-model-small-cn-0.22")
TAIL_SECONDS = 8
KEYWORDS = [
    "人工智能", "智能生成", "ai生成", "由ai", "由人工智能生成",
    "合成语音", "虚拟主播", "机器生成", "技术生成", "仅供参考试听",
]
ASCII_MAP = {"ai": "ai"}


def tail_wav(mp3, out):
    # decode last TAIL_SECONDS of audio to 16k mono pcm wav
    dur = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", mp3],
        capture_output=True, text=True).stdout.strip()
    try:
        total = float(dur)
    except ValueError:
        total = 0.0
    start = max(0.0, total - TAIL_SECONDS)
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-i", mp3,
         "-ac", "1", "-ar", "16000", "-f", "wav", out],
        check=True)
    return total


def transcribe(wav, model):
    from vosk import KaldiRecognizer, SetLogLevel
    SetLogLevel(-1)
    wf = wave.open(wav, "rb")
    rec = KaldiRecognizer(model, wf.getframerate())
    rec.SetWords(False)
    texts = []
    while True:
        data = wf.readframes(4000)
        if not data:
            break
        if rec.AcceptWaveform(data):
            texts.append(json.loads(rec.Result()).get("text", ""))
    texts.append(json.loads(rec.FinalResult()).get("text", ""))
    wf.close()
    return " ".join(t for t in texts if t)


def main():
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if len(sys.argv) > 1:  # optional explicit directory, used for regression tests
        files = sorted(glob.glob(os.path.join(sys.argv[1], "*.mp3")))
    else:
        files = sorted(glob.glob(os.path.join(repo, "assets", "audio", "*.mp3")))
    if not files and len(sys.argv) == 1:
        files = sorted(glob.glob(os.path.join(repo, "dist", "en", "assets", "audio", "*.mp3")))
    if not files:
        print("  no audio found")
        return 0
    if not os.path.isdir(MODEL_DIR):
        print(f"  WARN: cn model missing at {MODEL_DIR}, spoken disclosure check skipped")
        return 0
    from vosk import Model
    model = Model(MODEL_DIR)
    hits = 0
    tmpdir = tempfile.mkdtemp(prefix="audiocheck-")
    for mp3 in files:
        name = os.path.basename(mp3)
        wav = os.path.join(tmpdir, name + ".wav")
        try:
            total = tail_wav(mp3, wav)
            text = transcribe(wav, model).replace(" ", "")
        except Exception as exc:  # noqa: BLE001
            print(f"  ERROR {name}: {exc}")
            hits += 1
            continue
        low = text.lower()
        found = [k for k in KEYWORDS if k in low]
        flag = "HIT" if found else "ok"
        if found:
            hits += 1
        print(f"  [{flag}] {name} ({total:.1f}s) tail='{text[-60:]}'")
        if found:
            print(f"        matched: {', '.join(found)}")
    print(f"  audio disclosure hits: {hits}")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
