#!/usr/bin/env python3
"""Marca palavras do projeto aberto no tscaps com etiquetas (emphasis, accent, entity, number, quote).

Uso: marcar.py marcas.json
marcas.json = {"12": ["emphasis"], "3": ["number", "emphasis"], ...}
  (chave = índice da palavra na transcrição, começando em 0 — veja `marcar.py --listar`)
"""
import json, subprocess, sys


def tscaps(tool, args):
    out = subprocess.run(["tscaps", tool, json.dumps(args, ensure_ascii=False)], capture_output=True, text=True).stdout
    return json.loads(out[out.find("{"):])


def palavras():
    t = tscaps("get_transcript", {"detail": "timed"})["output"]
    ws = []
    for seg in t["segments"]:
        ws += [{"ref": w[0], "text": w[1], "start": w[2], "end": w[3]} for w in seg["words"]]
    return ws


ws = palavras()
if len(sys.argv) > 1 and sys.argv[1] == "--listar":
    print(" ".join(f"{i}:{w['text']}" for i, w in enumerate(ws)))
    sys.exit()
marcas = json.load(open(sys.argv[1]))
edits = [{"word": ws[int(i)]["ref"], "tags": tags} for i, tags in marcas.items()]
for k in range(0, len(edits), 50):
    r = tscaps("edit_words", {"edits": edits[k:k + 50]})
    print("ok" if r.get("ok") else r.get("problems"))
