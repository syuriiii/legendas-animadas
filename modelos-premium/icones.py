#!/usr/bin/env python3
"""Grava os ícones do lote Hollywood em tscaps/presets/templates/_assets/icone-*.svg.

Fluent Emoji Flat © Microsoft, licença MIT (github.com/microsoft/fluentui-emoji), pelo pacote npm
@iconify-json/fluent-emoji-flat. Uso: python3 icones.py <pasta do pacote>  (só para trocar ou somar ícone).
Chama, raio e sangue são desenhos próprios.
"""
import json, os, sys

ASSETS = "/home/user/editor/tscaps/presets/templates/_assets"
FLUENT = {"bomba": "bomb", "explosao": "collision", "foguete": "rocket", "coracao": "red-heart", "saco": "money-bag",
          "nota": "dollar-banknote", "moeda": "coin", "sirene": "police-car-light", "coroa": "crown",
          "brilho": "sparkles", "nave": "flying-saucer", "alvo": "bullseye", "lampada": "light-bulb"}
PROPRIOS = {
    "chama": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" preserveAspectRatio="none"><defs><linearGradient id="a" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#ffb300"/><stop offset=".45" stop-color="#ff5a00"/><stop offset="1" stop-color="#d81400" stop-opacity=".55"/></linearGradient><linearGradient id="b" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff2a8"/><stop offset="1" stop-color="#ff9a00" stop-opacity=".8"/></linearGradient></defs><path fill="url(#a)" d="M0 120V62C6 50 4 34 12 22c2 16 12 20 13 36 6-10 2-32 14-52 2 22 18 32 17 54 7-6 6-20 13-30 3 14 11 18 12 32 6-12 4-36 16-50 1 20 15 28 14 46 4-4 7-1 9 4v58z"/><path fill="url(#b)" d="M0 120V90c8-4 8-14 13-22 3 10 9 12 11 22 6-6 6-22 14-34 3 14 12 20 13 34 7-4 8-12 13-18 3 8 9 10 11 18 6-6 7-20 14-30 3 12 12 16 13 28 6-4 12-2 18 2v30z"/></svg>',
    "raio": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 90 204"><path fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round" d="M44 66 20 88l6 8L8 118M52 112l24 16-6 8 14 20"/><path fill="#fff" d="M58 0 34 62l14 6-22 50 18 4-12 82 34-96-18-5 22-46-15-6L76 0z"/></svg>',
    "sangue": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 170 75" preserveAspectRatio="none"><path fill="#c40012" d="M0 0h170v5c-7 0-7 5-8 12-1 9-7 9-8 0-1-7-3-10-8-10s-6 6-6 18-1 26-6 26-5-13-6-24-3-18-9-18-6 5-7 12-6 7-7 0-3-12-9-12-7 9-7 25-1 39-6 39-6-22-7-38S79 8 72 8s-7 6-8 14-7 8-8 0-3-13-9-13-7 8-8 20-1 20-5 20-5-9-6-20S24 8 17 8 9 12 9 18s-6 6-7 0-1-9-2-10z"/></svg>',
}

if __name__ == "__main__":
    ic = json.load(open(os.path.join(sys.argv[1], "icons.json")))["icons"]
    for nome, k in FLUENT.items():
        esticar = ' preserveAspectRatio="none"' if nome == "explosao" else ""  # a explosão acompanha a largura da palavra
        open(f"{ASSETS}/icone-{nome}.svg", "w").write(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"{esticar}>{ic[k]["body"]}</svg>\n')
    for nome, svg in PROPRIOS.items():
        open(f"{ASSETS}/icone-{nome}.svg", "w").write(svg + "\n")
    print(len(FLUENT) + len(PROPRIOS), "ícones gravados")
