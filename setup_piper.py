"""
Baixa o motor Piper TTS (binario Windows) e vozes neurais em portugues do Brasil.
Roda 100% local, sem API, sem nuvem. Execute uma vez:  python setup_piper.py
"""
import os
import sys
import zipfile
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
PIPER_DIR = os.path.join(BASE, "piper")
VOICES_DIR = os.path.join(BASE, "voices")

PIPER_ZIP_URL = (
    "https://github.com/rhasspy/piper/releases/download/"
    "2023.11.14-2/piper_windows_amd64.zip"
)

# Vozes neurais PT-BR (arquivo .onnx + config .onnx.json)
VOICE_BASE = "https://huggingface.co/rhasspy/piper-voices/resolve/main/pt/pt_BR"
VOICES = {
    "faber-medium": f"{VOICE_BASE}/faber/medium/pt_BR-faber-medium.onnx",
    "edresson-low": f"{VOICE_BASE}/edresson/low/pt_BR-edresson-low.onnx",
    "cadu-medium": f"{VOICE_BASE}/cadu/medium/pt_BR-cadu-medium.onnx",
    "jeff-medium": f"{VOICE_BASE}/jeff/medium/pt_BR-jeff-medium.onnx",
}


def _download(url, dest):
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        print(f"  ja existe: {os.path.basename(dest)}")
        return
    print(f"  baixando {os.path.basename(dest)} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length", 0))
        read = 0
        while True:
            chunk = r.read(1 << 16)
            if not chunk:
                break
            f.write(chunk)
            read += len(chunk)
            if total:
                pct = read * 100 // total
                print(f"\r    {pct}% ({read // 1024} KB)", end="", flush=True)
        print()


def setup_engine():
    print("== Motor Piper ==")
    os.makedirs(PIPER_DIR, exist_ok=True)
    exe = os.path.join(PIPER_DIR, "piper", "piper.exe")
    if os.path.exists(exe):
        print("  Piper ja instalado.")
        return
    zip_path = os.path.join(PIPER_DIR, "piper.zip")
    _download(PIPER_ZIP_URL, zip_path)
    print("  extraindo ...")
    with zipfile.ZipFile(zip_path) as z:
        z.extractall(PIPER_DIR)
    os.remove(zip_path)
    print("  ok.")


def setup_voices():
    print("== Vozes PT-BR ==")
    os.makedirs(VOICES_DIR, exist_ok=True)
    for name, onnx_url in VOICES.items():
        onnx = os.path.join(VOICES_DIR, f"pt_BR-{name}.onnx")
        _download(onnx_url, onnx)
        _download(onnx_url + ".json", onnx + ".json")


if __name__ == "__main__":
    try:
        setup_engine()
        setup_voices()
        print("\nTudo pronto! Rode:  python app.py")
    except Exception as e:
        print(f"\nERRO: {e}")
        sys.exit(1)
