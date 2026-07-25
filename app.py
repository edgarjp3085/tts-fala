"""
TTS Fala - Texto para Fala, gratuito, offline e sem limite de caracteres.
Motor: Piper TTS (neural, local). Sem API de terceiros, sem nuvem.
"""
import os
import io
import glob
import wave
import subprocess
import tempfile

from flask import Flask, request, jsonify, send_file, render_template

BASE = os.path.dirname(os.path.abspath(__file__))
PIPER_EXE = os.path.join(BASE, "piper", "piper", "piper.exe")
VOICES_DIR = os.path.join(BASE, "voices")

app = Flask(__name__)


def piper_available():
    return os.path.exists(PIPER_EXE)


def list_voices():
    """Retorna as vozes .onnx disponiveis na pasta voices/."""
    voices = []
    for onnx in sorted(glob.glob(os.path.join(VOICES_DIR, "*.onnx"))):
        name = os.path.splitext(os.path.basename(onnx))[0]
        voices.append({"id": name, "label": name.replace("_", " ")})
    return voices


def voice_path(voice_id):
    """Valida e devolve o caminho do modelo, evitando path traversal."""
    if not voice_id:
        return None
    safe = os.path.basename(voice_id)
    path = os.path.join(VOICES_DIR, f"{safe}.onnx")
    return path if os.path.exists(path) else None


def synth_piper(text, model, length_scale):
    """Sintetiza com Piper. length_scale > 1 = mais lento; < 1 = mais rapido."""
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        out_path = tmp.name
    try:
        proc = subprocess.run(
            [
                PIPER_EXE,
                "--model", model,
                "--output_file", out_path,
                "--length_scale", str(length_scale),
                "--sentence_silence", "0.3",
            ],
            input=text.encode("utf-8"),
            capture_output=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(proc.stderr.decode("utf-8", "ignore"))
        with open(out_path, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(out_path):
            os.remove(out_path)


def synth_pyttsx3(text, rate):
    """Fallback offline usando as vozes do Windows (SAPI5)."""
    import pyttsx3
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        out_path = tmp.name
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", rate)
        # tenta achar uma voz PT-BR instalada no Windows
        for v in engine.getProperty("voices"):
            if "brazil" in v.name.lower() or "portug" in v.name.lower():
                engine.setProperty("voice", v.id)
                break
        engine.save_to_file(text, out_path)
        engine.runAndWait()
        with open(out_path, "rb") as f:
            return f.read()
    finally:
        if os.path.exists(out_path):
            os.remove(out_path)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/voices")
def api_voices():
    return jsonify({
        "piper": piper_available(),
        "voices": list_voices(),
    })


@app.route("/api/preview/<voice_id>")
def api_preview(voice_id):
    model = voice_path(voice_id)
    if not model:
        return jsonify({"error": "Voz não encontrada."}), 404
    try:
        audio = synth_piper("Olá, eu sou uma voz do TTS Fala. Prazer em conhecer você!", model, 1.0)
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    return send_file(io.BytesIO(audio), mimetype="audio/wav")


@app.route("/api/synthesize", methods=["POST"])
def api_synthesize():
    data = request.get_json(force=True) or {}
    text = (data.get("text") or "").strip()
    if not text:
        return jsonify({"error": "Texto vazio."}), 400

    # speed 0.5 (lento) .. 2.0 (rapido) vindo do slider
    try:
        speed = float(data.get("speed", 1.0))
    except (TypeError, ValueError):
        speed = 1.0
    speed = max(0.5, min(2.0, speed))

    try:
        if piper_available():
            model = voice_path(data.get("voice")) or voice_path(
                list_voices()[0]["id"]
            )
            if not model:
                return jsonify({"error": "Nenhuma voz encontrada. Rode setup_piper.py."}), 500
            # length_scale e o inverso da velocidade
            length_scale = round(1.0 / speed, 3)
            audio = synth_piper(text, model, length_scale)
        else:
            # pyttsx3: rate em palavras/min (~200 = normal)
            audio = synth_pyttsx3(text, int(200 * speed))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return send_file(
        io.BytesIO(audio),
        mimetype="audio/wav",
        as_attachment=False,
        download_name="fala.wav",
    )


if __name__ == "__main__":
    engine = "Piper (neural PT-BR)" if piper_available() else "pyttsx3 (Windows SAPI)"
    print(f"\n  TTS Fala rodando com: {engine}")
    print("  Abra:  http://127.0.0.1:5000\n")
    app.run(host="127.0.0.1", port=5000, debug=False)
