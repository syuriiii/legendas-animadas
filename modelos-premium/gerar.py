#!/usr/bin/env python3
"""Gera os modelos premium (contraste de fontes) como templates nativos do tscaps.

Uso: python3 gerar.py            -> escreve em tscaps/presets/templates/<id>/ e registra
Depois: (cd tscaps && pnpm presets:build && pnpm templates:contract)
"""
import json, os, re

from modelos import MODELOS
from colecao import COLECAO, nome_exibido, nivel

RAIZ = "/home/user/editor/tscaps"
TPL = f"{RAIZ}/presets/templates"
NOMES_TS = f"{RAIZ}/apps/studio/src/core/templates/domain/BuiltinTemplateNames.ts"

FAMILIA = {
    "inter": "Inter Variable", "poppins": "Poppins", "montserrat": "Montserrat Variable",
    "anton": "Anton", "bebas-neue": "Bebas Neue", "manrope": "Manrope Variable",
    "raleway": "Raleway Variable", "dm-sans": "DM Sans Variable", "gabarito": "Gabarito Variable",
    "bricolage-grotesque": "Bricolage Grotesque Variable", "oswald": "Oswald Variable",
    "playfair-display": "Playfair Display Variable", "eb-garamond": "EB Garamond Variable",
    "dm-serif-display": "DM Serif Display", "fraunces": "Fraunces Variable", "lora": "Lora Variable",
    "dancing-script": "Dancing Script Variable", "pacifico": "Pacifico", "caveat": "Caveat Variable",
    "permanent-marker": "Permanent Marker", "kalam": "Kalam", "lobster": "Lobster", "jetbrains-mono": "JetBrains Mono Variable",
    "bangers": "Bangers", "bungee": "Bungee",
}
# fontes extras instaladas por fontes_novas.py
from fontes_novas_lista import FONTES as _FX
FAMILIA.update({i: f for i, f, _, _ in _FX})


# ---- Serifa padrão: Apple Garamond (pedido do usuário). Serifas de texto viram Apple Garamond; display
# com personalidade própria (Cinzel, Italiana, Abril, Gloock) e manuscritas ficam como estão.
SERIFA_PADRAO = "apple-garamond"
SERIFAS_TROCADAS = {"instrument-serif", "cormorant", "eb-garamond", "playfair-display", "bodoni-moda",
                    "fraunces", "lora", "dm-serif-display"}
TRACKING_GARAMOND = -0.01  # "-1": letras juntinhas em caixa baixa


def _peso_garamond(p):  # a família tem 300 / 400 / 700
    return 300 if p <= 350 else 400 if p <= 550 else 700


def padrao_serifa(m):
    """Troca a serifa do modelo pela Apple Garamond e acerta peso e espaçamento (alinhamento bom)."""
    from colecao import MANTER_SERIFA
    if m["id"] in MANTER_SERIFA:
        return m
    m = {**m, "base": dict(m["base"]), "tag": dict(m["tag"])}
    for k in ("base", "tag"):
        f = m[k]
        if f["fonte"] not in SERIFAS_TROCADAS:
            continue
        antiga = FAMILIA[f["fonte"]].replace(" Variable", "")
        m["descricao"] = m["descricao"].replace(antiga, "Apple Garamond")
        m["quando"] = m.get("quando", "").replace(antiga.split()[0] if antiga != "EB Garamond" else antiga, "Apple Garamond")
        f["fonte"], f["peso"] = SERIFA_PADRAO, _peso_garamond(f["peso"])
        caixa = f.get("caixa", m["base"].get("caixa", "none") if k == "tag" else "none")
        if caixa == "uppercase":
            f["esp"] = max(f.get("esp", 0), 0.04)  # versal precisa de ar; nunca apertar caixa alta
        else:
            f["esp"] = TRACKING_GARAMOND
    return m


# Kerning e ligaduras sempre ligados: o "alinhamento bom" das letras.
KERNING = "  font-kerning: normal;\n  font-feature-settings: 'kern' 1, 'liga' 1;\n  text-rendering: optimizeLegibility;\n"

TAGS_FORTES = ".word.emphasis, .word.entity, .word.number"


def ctrl_cor(id_, label, default, legend=None):
    c = {"id": id_, "label": label, "type": "color", "default": default, "group": "style", "subgroup": "colors"}
    if legend:
        c["legend"] = legend
    return c


def css_de(m):
    b, t = m["base"], m["tag"]
    usa = ["segment-typography", "word-layout", "soft-drop-shadow"]
    if b.get("sep") == "contorno":
        usa.append("text-stroke")
    anims = {m["mov"]["entrada"]} | ({m["mov"]["tag"]} if m["mov"].get("tag") else set())
    linhas = [f"@use '../_lib/{u}' as *;" for u in usa]
    linhas += [f"@use '../_lib/animation/{a}' as *;" for a in sorted(anims) if a]
    fam_b = FAMILIA[b["fonte"]]
    sombra = "soft-drop-shadow(0.05, 0.32)"
    ital = "italic" if b.get("italico") else "normal"
    css = "\n".join(linhas) + f"""

.segment {{
  @include segment-typography(
    $font-family: '{fam_b}',
    $font-size: {b['tam']}cqh,
    $font-weight: {b['peso']},
    $font-style: {ital},
    $letter-spacing: {b.get('esp', 0)}em,
    $line-height: {b.get('alt', 1.08)}em,
    $text-transform: {b.get('caixa', 'none')},
    $color: {b['cor']},
  );
""" + KERNING
    if m["mov"]["entrada"] == "rise-in":
        css += "  @include rise-in($element: 'segment', $distance: 0.28em, $delay: var(--on-segment-starts), $duration: 0.42s);\n"
    css += "}\n\n.line {\n  display: block;\n  position: relative;\n}\n\n.line + .line {\n  margin-top: var(--tscaps-line-spacing, 0em);\n}\n"
    if b.get("sep") == "placa":
        css += """
/* Placa escura atrás da linha, em pseudo-elemento para não entrar na medida da linha. */
.line::before {
  content: '';
  position: absolute;
  inset: -0.06em -0.42em;
  background: rgba(8, 8, 10, 0.62);
  border-radius: 0.22em;
  z-index: -1;
  pointer-events: none;
}
.segment {
  isolation: isolate;
}
"""
    css += f"""
.word {{
  @include word-layout({b.get('espaco', 0.12)}em);
  position: relative;
  text-shadow: {sombra};
"""
    if b.get("sep") == "contorno":
        css += "  @include text-stroke(0.07em, var(--tscaps-outline-color, #000000));\n"
    ent = m["mov"]["entrada"]
    if ent == "fade-in":
        css += "  @include fade-in($element: 'word', $delay: var(--on-word-being-narrated-starts), $from-opacity: 0, $duration: 0.18s);\n"
    elif ent == "pop-in":
        css += "  @include pop-in($element: 'word', $amount: 0.12, $delay: var(--on-word-being-narrated-starts), $duration: 0.3s);\n"
    css += "}\n"

    narr = m.get("fala", "nada")
    if narr == "apaga":
        css += "\n.word-not-narrated-yet {\n  opacity: 0.38;\n}\n"
    elif narr == "cor":
        css += f"\n.word-being-narrated {{\n  color: var(--tscaps-highlight-color, {m['cor_fala']});\n}}\n"

    # ---- palavras de apoio (accent): só cor
    css += f"\n.word.accent {{\n  color: var(--tscaps-accent-color, {m.get('cor_apoio', t['cor'])});\n}}\n"

    # ---- palavra-chave: contraste de fonte
    fam_t = FAMILIA[t["fonte"]]
    css += f"""
/* A palavra que carrega a frase troca de família: é o contraste que dá o ar premium. */
{TAGS_FORTES} {{
  font-family: var(--tscaps-tag-font-family, '{fam_t}');
  font-weight: {t['peso']};
  font-style: {'italic' if t.get('italico') else 'normal'};
  font-size: calc(1em * var(--tscaps-tag-font-scale, {t['escala']}));
  text-transform: {t.get('caixa', 'none')};
  letter-spacing: {t.get('esp', 0)}em;
  color: var(--tscaps-tag-color, {t['cor']});
  /* itálicos e manuscritas avançam sobre a palavra vizinha: um respiro extra dos dois lados */
  margin: 0 calc(var(--tscaps-word-spacing, {b.get('espaco', 0.12)}em) + {t.get('respiro', 0.1)}em);
"""
    fx = t.get("fx", "nada")
    if fx == "brilho":
        css += f"  text-shadow: 0 0 0.06em var(--tscaps-tag-color, {t['cor']}), 0 0 0.42em color-mix(in srgb, var(--tscaps-tag-color, {t['cor']}) 55%, transparent), {sombra};\n"
    if fx in ("placa", "adesivo"):
        css += (f"  background: {t['fundo']};\n  padding: 0.02em 0.22em 0.06em;\n  border-radius: 0.16em;\n"
                f"  text-shadow: none;\n  -webkit-text-stroke: 0;\n  box-shadow: 0 0.08em 0.22em rgba(0, 0, 0, 0.35);\n")
    if fx == "adesivo" or t.get("giro"):
        css += f"  rotate: {t.get('giro', -3)}deg;\n"
    if fx == "marca":
        css += (f"  background: linear-gradient(transparent 58%, {t['fundo']} 58%, {t['fundo']} 94%, transparent 94%);\n"
                "  padding: 0 0.1em;\n")
    tm = m["mov"].get("tag")
    if tm == "scale-in":
        fo = 0 if ent in ("fade-in",) else 1
        css += f"  @include scale-in($element: 'word', $from: 0.55, $peak: 1.08, $delay: var(--on-word-being-narrated-starts), $from-opacity: {fo}, $duration: 0.34s);\n"
    css += "}\n"
    if fx == "sublinhado":
        css += f"""
{', '.join(s + '::after' for s in TAGS_FORTES.split(', '))} {{
  content: '';
  position: absolute;
  left: 0.04em;
  right: 0.04em;
  bottom: -0.06em;
  height: 0.065em;
  border-radius: 0.04em;
  background: var(--tscaps-tag-color, {t['cor']});
}}
"""
    return css


def json_de(m):
    b, t = m["base"], m["tag"]
    ctrls = [ctrl_cor("primary-color", "Texto", b["cor"]),
             ctrl_cor("tag-color", "Palavra-chave", t["cor"], "Cor da palavra que carrega a frase."),
             ctrl_cor("accent-color", "Palavras de apoio", m.get("cor_apoio", t["cor"]))]
    if m.get("fala") == "cor":
        ctrls.append(ctrl_cor("highlight-color", "Palavra falada", m["cor_fala"]))
    if b.get("sep") == "contorno":
        ctrls.append(ctrl_cor("outline-color", "Contorno", "#000000"))
        ctrls.append({"id": "outline-thickness", "label": "Espessura do contorno", "type": "float", "default": 0.07,
                      "min": 0, "max": 0.3, "step": 0.01, "unit": "em", "group": "style", "subgroup": "appearance"})
    ctrls += [
        {"id": "tag-font-family", "label": "Fonte de contraste", "type": "font", "default": t["fonte"],
         "group": "style", "subgroup": "appearance", "legend": "Fonte da palavra-chave e dos nomes."},
        {"id": "tag-font-scale", "label": "Tamanho do destaque", "type": "float", "default": t["escala"],
         "min": 0.8, "max": 2.4, "step": 0.05, "group": "style", "subgroup": "appearance"},
    ]
    return {
        "name": nome_exibido(m["id"], m["nome"]),
        "category": m["categoria"],
        "description": m["descricao"],
        "addedOn": "2026-12-03",
        "typography": {
            "fontStack": b["fonte"], "fontWeight": b["peso"], "fontSize": b["tam"],
            "letterSpacing": b.get("esp", 0), "wordSpacing": b.get("espaco", 0.12), "lineSpacing": 0,
            "textCase": b.get("caixa", "none"), "textAlign": "center", "italic": bool(b.get("italico")),
        },
        "styleControls": ctrls,
        "segmentSplitters": [{"type": "boundary", "mode": "clause"},
                             {"type": "optimal_limit_by_chars", "maxChars": m.get("max_chars", 24), "minChars": 6}],
        "lineSplitter": {"type": "balanced-pixel-width", "minLines": 1, "maxLines": m.get("max_linhas", 2),
                         "maxWidthRatio": m.get("largura", 0.7)},
        "alignment": {"verticalAlign": "bottom", "verticalOffset": m.get("altura", 0.7),
                      "horizontalAlign": "center", "horizontalOffset": 0.5},
        "effects": [{"type": "gap_free", "enabled": True}, {"type": "smart_punctuation", "enabled": True}],
    }


def main():
    ids = []
    for m in map(padrao_serifa, MODELOS):
        d = os.path.join(TPL, m["id"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "style.scss"), "w").write(css_de(m))
        open(os.path.join(d, "template.json"), "w").write(json.dumps(json_de(m), ensure_ascii=False, indent=2) + "\n")
        ids.append(m["id"])
    from cinematicos import gerar_cine
    import hollywood  # noqa: F401  (soma as fichas do lote Hollywood à lista CINE)
    ids += gerar_cine()
    # registra no fim da galeria (o primeiro da lista continua sendo o fallback)
    ts = open(NOMES_TS).read()
    ts = re.sub(r"\n  // Premium \(legenda-ia\)\n(  '[^']+',\n)*", "\n", ts)
    ordem = list(COLECAO)
    ids.sort(key=lambda i: (nivel(i), ordem.index(i) if i in ordem else 999))  # favoritas primeiro na galeria
    bloco = "  // Premium (legenda-ia)\n" + "".join(f"  '{i}',\n" for i in ids)
    ts = re.sub(r"\n\];", "\n" + bloco + "];", ts, count=1)
    open(NOMES_TS, "w").write(ts)
    print(f"{len(ids)} modelos gerados: {' '.join(ids)}")


if __name__ == "__main__":
    main()
