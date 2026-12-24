"""Passo 1 — transcreve um vídeo/áudio com WhisperX e gera palavras com tempo exato.

Uso: python transcrever.py <video_ou_audio> <saida_palavras.json> [--idioma pt] [--modelo small]
Saída: [{"id": "w0", "text": "Você", "start": 0.12, "end": 0.40}, ...]
"""
import argparse, json, subprocess, tempfile, os, warnings

warnings.filterwarnings("ignore")


def silencio_final(path):
    """Início do último silêncio (o Whisper inventa palavras nele)."""
    out = subprocess.run(
        ["ffmpeg", "-i", path, "-af", "silencedetect=noise=-35dB:d=0.6", "-f", "null", "-"],
        capture_output=True, text=True).stderr
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                "-of", "csv=p=0", path], capture_output=True, text=True).stdout)
    starts = [float(l.split("silence_start: ")[1]) for l in out.splitlines() if "silence_start" in l]
    ends = [l for l in out.splitlines() if "silence_end" in l]
    if starts and len(starts) > len(ends):  # silêncio que vai até o fim
        return starts[-1]
    return dur


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--idioma", default="pt")
    ap.add_argument("--modelo", default="small")
    a = ap.parse_args()

    import whisperx
    with tempfile.TemporaryDirectory() as td:
        wav = os.path.join(td, "a.wav")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.entrada, "-ac", "1", "-ar", "16000", wav], check=True)
        audio = whisperx.load_audio(wav)
        model = whisperx.load_model(a.modelo, "cpu", compute_type="int8", language=a.idioma)
        res = model.transcribe(audio, batch_size=8, language=a.idioma)
        align_model, meta = whisperx.load_align_model(language_code=a.idioma, device="cpu")
        res = whisperx.align(res["segments"], align_model, meta, audio, "cpu")
        corte = silencio_final(wav)

    palavras, ultimo_fim = [], 0.0
    for seg in res["segments"]:
        for w in seg.get("words", []):
            txt = w["word"].strip()
            if not txt or txt in {"♪", "�"}:
                continue
            # palavras sem alinhamento (números, por ex.) herdam o tempo vizinho
            start = w.get("start", ultimo_fim)
            end = w.get("end", start + 0.25)
            if start >= corte:
                continue
            palavras.append({"id": f"w{len(palavras)}", "text": txt,
                             "start": round(start, 3), "end": round(end, 3)})
            ultimo_fim = end
    json.dump(palavras, open(a.saida, "w"), ensure_ascii=False, indent=1)
    print(f"{len(palavras)} palavras -> {a.saida}")
    print(" ".join(p["text"] for p in palavras))


if __name__ == "__main__":
    main()
