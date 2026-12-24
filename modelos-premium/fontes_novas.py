#!/usr/bin/env python3
"""Registra fontes extras no tscaps (fonts.css + FontFamilyCatalog + FontStackCatalog).
Idempotente: pode rodar de novo. Para adicionar uma fonte: `pnpm add` o pacote em apps/studio,
acrescente uma linha em FONTES e rode este script + ponte-tscaps/recompilar.sh.
"""
import re

STUDIO = "/home/user/editor/tscaps/apps/studio"
# id, família registrada, imports css, tipo de fallback (serif | sans | condensada)
from fontes_novas_lista import FONTES

FALLBACK = {  # faces das outras escritas, copiadas de pilhas parecidas do catálogo
    "serif": dict(arabic="Amiri", hebrew="Assistant Variable", cyrillic="EB Garamond Variable", greek="EB Garamond Variable",
                  bengali="Noto Serif Bengali Variable", telugu="Noto Serif Telugu Variable",
                  tamil="Noto Serif Tamil Variable", thai="Noto Serif Thai Variable"),
    "sans": dict(arabic="Vazirmatn Variable", hebrew="Heebo Variable", cyrillic="Inter Variable", greek="Inter Variable",
                 bengali="Noto Sans Bengali Variable", telugu="Noto Sans Telugu Variable",
                 tamil="Noto Sans Tamil Variable", thai="Noto Sans Thai Variable"),
    "condensada": dict(arabic="Lalezar", hebrew="Heebo Variable", cyrillic="Oswald Variable", greek="Inter Variable",
                       bengali="Noto Sans Bengali Variable", telugu="Noto Sans Telugu Variable",
                       tamil="Noto Sans Tamil Variable", thai="Noto Sans Thai Variable"),
}
MARCA_I, MARCA_F = "/* >>> fontes legenda-ia */", "/* <<< fontes legenda-ia */"


def bloco(texto, novo):
    texto = re.sub(r"[ ]*" + re.escape(MARCA_I) + r".*?" + re.escape(MARCA_F) + r"\n?", "", texto, flags=re.S)
    return texto, novo


# 1) fonts.css — no fim do grupo de fontes latinas, antes do bloco árabe/hebraico
css = open(f"{STUDIO}/src/styles/fonts.css").read()
css, _ = bloco(css, None)
imports = MARCA_I + "\n" + "".join(f"@import '{i}';\n" for _, _, imps, _ in FONTES for i in imps) + MARCA_F + "\n"
css = css.replace("/* Arabic, Hebrew and Urdu.", imports + "\n/* Arabic, Hebrew and Urdu.", 1)
open(f"{STUDIO}/src/styles/fonts.css", "w").write(css)

# 2) FontFamilyCatalog — depois da Dancing Script
fc = open(f"{STUDIO}/src/core/fonts/domain/FontFamilyCatalog.ts").read()
fc, _ = bloco(fc, None)
linhas = "  " + MARCA_I + "\n" + "".join(f"  {{ family: '{fam}', draws: LATIN }},\n" for _, fam, _, _ in FONTES) + "  " + MARCA_F + "\n"
ancora = "  { family: 'Dancing Script Variable', draws: LATIN },\n"
assert ancora in fc
fc = fc.replace(ancora, ancora + linhas, 1)
open(f"{STUDIO}/src/core/fonts/domain/FontFamilyCatalog.ts", "w").write(fc)

# 3) FontStackCatalog — no fim de FONT_STACKS
sc = open(f"{STUDIO}/src/core/fonts/domain/FontStackCatalog.ts").read()
sc, _ = bloco(sc, None)
ent = "  " + MARCA_I + "\n"
for id_, fam, _, tipo in FONTES:
    f = FALLBACK[tipo]
    ent += (f"  {{\n    id: '{id_}',\n    faces: {{\n      latin: '{fam}',\n      arabic: '{f['arabic']}',\n"
            f"      hebrew: '{f['hebrew']}',\n      urdu: 'Noto Nastaliq Urdu',\n      cyrillic: '{f['cyrillic']}',\n"
            f"      greek: '{f['greek']}',\n      devanagari: 'Poppins',\n      bengali: '{f['bengali']}',\n"
            f"      telugu: '{f['telugu']}',\n      tamil: '{f['tamil']}',\n      thai: '{f['thai']}',\n    }},\n  }},\n")
ent += "  " + MARCA_F + "\n"
sc = re.sub(r"\},\s*\];\n\n/\*\* The stack a template falls back", "},\n];\n\n/** The stack a template falls back", sc, count=1)
fim = sc.index("];\n\n/** The stack a template falls back")
sc = sc[:fim] + ent + sc[fim:]
open(f"{STUDIO}/src/core/fonts/domain/FontStackCatalog.ts", "w").write(sc)
print(f"{len(FONTES)} fontes registradas")
