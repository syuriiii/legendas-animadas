#!/usr/bin/env python3
"""Lote 2: modelos CINEMATOGRÁFICOS — cada um com um movimento próprio, escrito à mão.

Movimentos portados de bibliotecas MIT do GitHub (ideias, não código):
  vysmo/text (blur-rise, depth-zoom, flip-x, rotate-y-in-deep, haze, tracking), hyperframes-motion
  (dolly-in, chromatic, motion-blur-in), kinetic-typography-skills (mask line-lift, clip wipe,
  cubic-bezier(0.16,1,0.3,1), stagger de letra 20–40 ms / palavra 40–70 ms), typecn (Vertical Rolling,
  Stacked Echo, Editorial Split).

Uso: python3 cinematicos.py  (é chamado também por gerar.py) -> tscaps/presets/templates/<id>/
"""
import json, os

from gerar import FAMILIA, TPL, json_de, padrao_serifa, KERNING

EASE = "cubic-bezier(0.16, 1, 0.3, 1)"      # expo-out: o "assentar" de abertura de filme
EASE_MOLA = "cubic-bezier(0.34, 1.45, 0.5, 1)"  # mola curta
TAGS = ".word.emphasis, .word.entity, .word.number"

# Tempo de letra preso à fala e ao tempo em tela (padrão D da doc), para nunca ser cortado no meio.
EM_TELA = "(var(--on-segment-ends, 1s) - var(--on-word-being-narrated-starts))"
def atraso_letra(teto="0.42s"):
    return (f"calc(var(--on-word-being-narrated-starts) + min(var(--word-being-narrated-duration), {teto}, "
            f"{EM_TELA} * 0.45) * var(--letter-index) / var(--letter-count))")
def dur_letra(d="0.5s"):
    return f"min({d}, {EM_TELA} * 0.5)"
# Palavras em cascata quando a frase entra (não esperam a fala): editorial / trailer.
ATRASO_CASCATA = "calc(var(--on-segment-starts) + var(--cine-line-delay, 0s) + var(--word-index) * 0.07s)"
ATRASO_LINHAS = """
.line + .line {
  --cine-line-delay: 0.16s;
}
.line + .line + .line {
  --cine-line-delay: 0.32s;
}
"""

# ------------------------------------------------------------------ movimentos
# Cada um: element (onde toca), letras (modo letra), css (regras extra), kf (keyframes)
MOV = {}

MOV["foco"] = dict(  # Blur Resolve letra a letra
    letras=True, css=f"""
.letter {{
  display: inline-block;
  @include declared.animation('cine-foco', 'letter', $keyframes: ('cine-foco',));
  @include declared.plays('letter', $entrance: cine-foco {dur_letra('0.55s')} {atraso_letra()} {EASE} both);
}}
""", kf="""
@keyframes cine-foco {
  from { opacity: 0; filter: blur(0.22em); transform: translateY(0.18em) scale(1.12); }
  40% { opacity: 1; }
  to { opacity: 1; filter: blur(0); transform: none; }
}
""")

MOV["cortina"] = dict(  # Mask line-lift: as palavras sobem por baixo de uma borda invisível
    css=f"""
.line {{
  clip-path: inset(-1.2em -2em -0.24em -2em);
}}
{ATRASO_LINHAS}
.word {{
  @include declared.animation('cine-cortina', 'word', $keyframes: ('cine-cortina',));
  @include declared.plays('word', $entrance: cine-cortina 0.62s {ATRASO_CASCATA} {EASE} both);
}}
""", kf="""
@keyframes cine-cortina {
  from { transform: translateY(1.35em) rotate(4deg); opacity: 0; }
  20% { opacity: 1; }
  to { transform: none; opacity: 1; }
}
""")

MOV["dolly"] = dict(  # Dolly-in / depth zoom da frase inteira, lento como trailer
    css=f"""
.segment {{
  @include declared.animation('cine-dolly', 'segment', $keyframes: ('cine-dolly',));
  @include declared.plays('segment', $entrance: cine-dolly 1.1s var(--on-segment-starts) {EASE} both);
}}
.word {{
  @include declared.animation('cine-acende', 'word', $keyframes: ('cine-acende',));
  @include declared.plays('word', $entrance: cine-acende 0.5s var(--on-word-being-narrated-starts) ease-out both);
}}
""", kf="""
@keyframes cine-dolly {
  from { transform: scale(1.32); filter: blur(0.12em); opacity: 0; }
  35% { opacity: 1; }
  to { transform: none; filter: blur(0); opacity: 1; }
}
@keyframes cine-acende {
  from { opacity: 0.35; }
  to { opacity: 1; }
}
""")

MOV["convergir"] = dict(  # Tracking-in: as letras chegam espalhadas e se juntam
    letras=True, css=f"""
.letter {{
  display: inline-block;
  @include declared.animation('cine-convergir', 'letter', $keyframes: ('cine-convergir',));
  @include declared.plays('letter', $entrance: cine-convergir {dur_letra('0.7s')}
    calc(var(--on-word-being-narrated-starts) - 0.05s) {EASE} both);
}}
""", kf="""
@keyframes cine-convergir {
  from {
    opacity: 0;
    filter: blur(0.08em);
    transform: translateX(calc((var(--letter-index) - (var(--letter-count) - 1) / 2) * 0.42em));
  }
  50% { opacity: 1; }
  to { opacity: 1; filter: blur(0); transform: none; }
}
""")

MOV["virada"] = dict(  # Flip 3D: cada letra tomba de cima, em perspectiva
    letras=True, css=f"""
.word {{
  perspective: 3em;
}}
.letter {{
  display: inline-block;
  transform-origin: 50% 0;
  backface-visibility: hidden;
  @include declared.animation('cine-virada', 'letter', $keyframes: ('cine-virada',));
  @include declared.plays('letter', $entrance: cine-virada {dur_letra('0.6s')} {atraso_letra('0.35s')} {EASE_MOLA} both);
}}
""", kf="""
@keyframes cine-virada {
  from { transform: rotateX(-100deg); opacity: 0; }
  30% { opacity: 1; }
  to { transform: none; opacity: 1; }
}
""")

MOV["rolagem"] = dict(  # Vertical rolling headline: letras sobem de dentro da palavra
    letras=True, css=f"""
.word {{
  clip-path: inset(-0.4em -0.3em -0.06em -0.3em);
}}
.letter {{
  display: inline-block;
  @include declared.animation('cine-rolagem', 'letter', $keyframes: ('cine-rolagem',));
  @include declared.plays('letter', $entrance: cine-rolagem {dur_letra('0.5s')} {atraso_letra('0.3s')} {EASE} both);
}}
""", kf="""
@keyframes cine-rolagem {
  from { transform: translateY(1.05em); }
  to { transform: none; }
}
""")

MOV["neblina"] = dict(  # Haze: a palavra sai da névoa, larga e desfocada
    css=f"""
.word {{
  @include declared.animation('cine-neblina', 'word', $keyframes: ('cine-neblina',));
  @include declared.plays('word', $entrance: cine-neblina 0.8s calc(var(--on-word-being-narrated-starts) - 0.08s) {EASE} both);
}}
""", kf="""
@keyframes cine-neblina {
  from { opacity: 0; filter: blur(0.32em); transform: scaleX(1.28) translateY(-0.06em); }
  45% { opacity: 0.85; }
  to { opacity: 1; filter: blur(0); transform: none; }
}
""")

MOV["assinatura"] = dict(  # Palavras sobem macias; a manuscrita se escreve da esquerda para a direita
    css=f"""
.word {{
  @include declared.animation('cine-sobe', 'word', $keyframes: ('cine-sobe',));
  @include declared.plays('word', $entrance: cine-sobe 0.5s var(--on-word-being-narrated-starts) {EASE} both);
}}
{TAGS} {{
  @include declared.animation('cine-escreve', 'word', $keyframes: ('cine-escreve',));
  @include declared.plays('word', $entrance: cine-escreve
    min(0.9s, calc(var(--on-segment-ends, 1s) - var(--on-word-being-narrated-starts)) * 0.6)
    var(--on-word-being-narrated-starts) cubic-bezier(0.45, 0.05, 0.35, 1) both);
}}
""", kf="""
@keyframes cine-sobe {
  from { opacity: 0; transform: translateY(0.3em); filter: blur(0.06em); }
  to { opacity: 1; transform: none; filter: blur(0); }
}
@keyframes cine-escreve {
  from { clip-path: inset(-0.6em 100% -0.6em -0.4em); }
  to { clip-path: inset(-0.6em -0.4em -0.6em -0.4em); }
}
""")

MOV["prisma"] = dict(  # Chromatic split: vermelho e ciano se separam e colapsam na letra
    css=f"""
.word {{
  @include declared.animation('cine-prisma', 'word', $keyframes: ('cine-prisma',));
  @include declared.plays('word', $entrance: cine-prisma 0.42s var(--on-word-being-narrated-starts) {EASE} both);
}}
""", kf="""
@keyframes cine-prisma {
  from {
    opacity: 0;
    transform: skewX(-14deg) scale(1.18);
    text-shadow: -0.16em 0 0 rgba(255, 40, 90, 0.85), 0.16em 0 0 rgba(0, 230, 255, 0.85);
  }
  30% { opacity: 1; }
  60% { text-shadow: -0.04em 0 0 rgba(255, 40, 90, 0.7), 0.04em 0 0 rgba(0, 230, 255, 0.7); }
  to { opacity: 1; transform: none; }
}
""")

MOV["orbita"] = dict(  # Rotate-Y deep: palavras giram de perfil para frente, em cascata
    css=f"""
.line {{
  perspective: 6em;
}}
{ATRASO_LINHAS}
.word {{
  transform-origin: 50% 50% -1.2em;
  @include declared.animation('cine-orbita', 'word', $keyframes: ('cine-orbita',));
  @include declared.plays('word', $entrance: cine-orbita 0.75s {ATRASO_CASCATA} {EASE} both);
}}
""", kf="""
@keyframes cine-orbita {
  from { transform: rotateY(-88deg); opacity: 0; filter: blur(0.05em); }
  35% { opacity: 1; }
  to { transform: none; opacity: 1; filter: blur(0); }
}
""")

MOV["estrondo"] = dict(  # Slam: a palavra cai da câmera com desfoque de movimento
    css=f"""
.word {{
  @include declared.animation('cine-estrondo', 'word', $keyframes: ('cine-estrondo',));
  @include declared.plays('word', $entrance: cine-estrondo 0.36s var(--on-word-being-narrated-starts) cubic-bezier(0.2, 0.9, 0.25, 1.15) both);
}}
""", kf="""
@keyframes cine-estrondo {
  from { opacity: 0; transform: scale(2.3); filter: blur(0.14em); }
  45% { opacity: 1; filter: blur(0); }
  to { opacity: 1; transform: none; }
}
""")

MOV["varredura"] = dict(  # Clip wipe: cada linha é revelada por uma cortina da esquerda
    css=f"""
{ATRASO_LINHAS}
.line {{
  @include declared.animation('cine-varredura', 'line', $keyframes: ('cine-varredura',));
  @include declared.plays('line', $entrance: cine-varredura 0.7s calc(var(--on-segment-starts) + var(--cine-line-delay, 0s)) cubic-bezier(0.65, 0, 0.35, 1) both);
}}
""", kf="""
@keyframes cine-varredura {
  from { clip-path: inset(-0.8em 100% -0.8em -1em); transform: translateX(-0.25em); }
  to { clip-path: inset(-0.8em -1em -0.8em -1em); transform: none; }
}
""")

MOV["queda"] = dict(  # Char cascade: letras caem girando e assentam com mola
    letras=True, css=f"""
.letter {{
  display: inline-block;
  @include declared.animation('cine-queda', 'letter', $keyframes: ('cine-queda',));
  @include declared.plays('letter', $entrance: cine-queda {dur_letra('0.55s')} {atraso_letra('0.38s')} {EASE_MOLA} both);
}}
""", kf="""
@keyframes cine-queda {
  from { opacity: 0; transform: translateY(-0.7em) rotate(-14deg); }
  35% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
""")

MOV["eco"] = dict(  # Stacked echo: rastros da palavra se recolhem até ela
    css=f"""
.word {{
  @include declared.animation('cine-eco', 'word', $keyframes: ('cine-eco',));
  @include declared.plays('word', $entrance: cine-eco 0.55s var(--on-word-being-narrated-starts) {EASE} both);
}}
""", kf="""
@keyframes cine-eco {
  from {
    opacity: 0;
    transform: translateY(0.5em);
    text-shadow: 0 -0.3em 0 rgba(255, 255, 255, 0.35), 0 -0.6em 0 rgba(255, 255, 255, 0.18), 0 -0.9em 0 rgba(255, 255, 255, 0.08);
  }
  25% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
""")


# ---------------- lote 3: a família do véu (letra a letra, serifa grande, revelação junto da fala)
MOV["lume"] = dict(  # letras nascem de um clarão de luz e esfriam até a cor
    letras=True, css=f"""
.letter {{
  display: inline-block;
  @include declared.animation('cine-lume', 'letter', $keyframes: ('cine-lume',));
  @include declared.plays('letter', $entrance: cine-lume {dur_letra('0.7s')} {atraso_letra()} {EASE} both);
}}
""", kf="""
@keyframes cine-lume {
  from { opacity: 0; filter: blur(0.14em) brightness(2.6); text-shadow: 0 0 0.35em rgba(255, 244, 220, 0.95), 0 0 0.9em rgba(255, 230, 180, 0.6); }
  35% { opacity: 1; filter: blur(0.02em) brightness(1.6); }
  to { opacity: 1; filter: none; }
}
""")

MOV["brisa"] = dict(  # letras chegam com o vento, da direita, desfocadas e inclinadas
    letras=True, css=f"""
.letter {{
  display: inline-block;
  @include declared.animation('cine-brisa', 'letter', $keyframes: ('cine-brisa',));
  @include declared.plays('letter', $entrance: cine-brisa {dur_letra('0.65s')} {atraso_letra()} {EASE} both);
}}
""", kf="""
@keyframes cine-brisa {
  from { opacity: 0; filter: blur(0.16em); transform: translate(0.55em, -0.08em) skewX(-18deg); }
  45% { opacity: 1; }
  to { opacity: 1; filter: blur(0); transform: none; }
}
""")

MOV["cristal"] = dict(  # cada letra vem de perto da câmera e pousa em foco (profundidade por letra)
    letras=True, css=f"""
.letter {{
  display: inline-block;
  @include declared.animation('cine-cristal', 'letter', $keyframes: ('cine-cristal',));
  @include declared.plays('letter', $entrance: cine-cristal {dur_letra('0.6s')} {atraso_letra()} {EASE} both);
}}
""", kf="""
@keyframes cine-cristal {
  from { opacity: 0; filter: blur(0.2em); transform: scale(2.1); }
  40% { opacity: 1; }
  to { opacity: 1; filter: blur(0); transform: none; }
}
""")

MOV["miragem"] = dict(  # letras se erguem esticadas do chão, como calor sobre o asfalto
    letras=True, css=f"""
.letter {{
  display: inline-block;
  transform-origin: 50% 100%;
  @include declared.animation('cine-miragem', 'letter', $keyframes: ('cine-miragem',));
  @include declared.plays('letter', $entrance: cine-miragem {dur_letra('0.7s')} {atraso_letra()} {EASE} both);
}}
""", kf="""
@keyframes cine-miragem {
  from { opacity: 0; filter: blur(0.12em); transform: scaleY(1.9) scaleX(0.7) translateY(0.1em); }
  45% { opacity: 1; }
  to { opacity: 1; filter: blur(0); transform: none; }
}
""")

# do centro para as pontas: a distância da letra ao meio da palavra decide o atraso
_CENTRO = "max(var(--letter-index) - (var(--letter-count) - 1) / 2, (var(--letter-count) - 1) / 2 - var(--letter-index))"
MOV["murmurio"] = dict(  # a palavra acende do meio para fora, saindo do desfoque
    letras=True, css=f"""
.letter {{
  display: inline-block;
  @include declared.animation('cine-murmurio', 'letter', $keyframes: ('cine-murmurio',));
  @include declared.plays('letter', $entrance: cine-murmurio {dur_letra('0.6s')}
    calc(var(--on-word-being-narrated-starts) + min(var(--word-being-narrated-duration), 0.36s, {EM_TELA} * 0.4)
      * {_CENTRO} / max(1, var(--letter-count) / 2)) {EASE} both);
}}
""", kf="""
@keyframes cine-murmurio {
  from { opacity: 0; filter: blur(0.24em); transform: translateY(-0.1em) scale(0.9); }
  40% { opacity: 1; }
  to { opacity: 1; filter: blur(0); transform: none; }
}
""")


# ---------------- lote 4: sem desfoque — brilho, digitação, neon, marca-texto, zíper
MOV["reluz"] = dict(  # palavras sobem limpas; a palavra-chave é metal: um reflexo de luz passa por ela e uma estrela pisca
    css=f"""
.word {{
  @include declared.animation('cine-surge', 'word', $keyframes: ('cine-surge',));
  @include declared.plays('word', $entrance: cine-surge 0.45s var(--on-word-being-narrated-starts) {EASE} both);
}}
{TAGS} {{
  background-image: linear-gradient(105deg, var(--tscaps-tag-color, #E9C46A) 0%, var(--tscaps-tag-color, #E9C46A) 40%,
    #FFFBF0 50%, var(--tscaps-tag-color, #E9C46A) 60%, var(--tscaps-tag-color, #E9C46A) 100%);
  background-size: 320% 100%;
  background-position: 0% 0;
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
  text-shadow: none;
  padding: 0.24em 0.1em 0.26em;
  margin-block: -0.24em -0.26em;
  filter: drop-shadow(0 0 0.16em color-mix(in srgb, var(--tscaps-tag-color, #E9C46A) 60%, transparent))
    drop-shadow(0.03em 0.05em 0.06em rgba(0, 0, 0, 0.55));
  @include declared.animation('cine-reluz', 'word', $keyframes: ('cine-reluz', 'cine-faisca'));
  @include declared.plays('word', $entrance: cine-reluz
    min(1.2s, calc(var(--on-segment-ends, 1s) - var(--on-word-being-narrated-starts)) * 0.8)
    var(--on-word-being-narrated-starts) cubic-bezier(0.3, 0.7, 0.3, 1) both);
}}
/* a estrela de quatro pontas que pisca no canto da palavra, desenhada com clip-path (não depende de fonte) */
{', '.join(t + '::after' for t in TAGS.split(', '))} {{
  content: '';
  position: absolute;
  top: -0.12em;
  right: -0.18em;
  width: 0.36em;
  height: 0.36em;
  background: #FFFFFF;
  clip-path: polygon(50% 0, 60% 40%, 100% 50%, 60% 60%, 50% 100%, 40% 60%, 0 50%, 40% 40%);
  animation: cine-faisca 0.7s calc(var(--on-word-being-narrated-starts) + 0.18s) ease-out both;
}}
""", kf="""
@keyframes cine-surge {
  from { opacity: 0; transform: translateY(0.28em); }
  to { opacity: 1; transform: none; }
}
@keyframes cine-reluz {
  from { opacity: 0; transform: scale(0.82); background-position: 100% 0; }
  22% { opacity: 1; transform: scale(1.05); }
  38% { transform: none; }
  to { opacity: 1; transform: none; background-position: 0% 0; }
}
@keyframes cine-faisca {
  from { transform: scale(0) rotate(-90deg); opacity: 0; }
  45% { transform: scale(1.25) rotate(0deg); opacity: 1; }
  to { transform: scale(0) rotate(90deg); opacity: 0; }
}
""")

_EMB = {  # sequências de caracteres de "decodificação", uma por variação
    1: "'#' '7' '%' 'K' '&' '0'",
    2: "'$' 'X' '1' '@' 'Q' '/'",
    3: "'*' '4' '?' 'M' '=' '9'",
}
def _emb_kf(n):
    cs = _EMB[n].split(" ")
    passos = "".join(f"  {round(1 + i * 9, 1)}% {{ content: {c}; }}\n" for i, c in enumerate(cs))
    return f"@keyframes cine-embaralha-{n} {{\n  from {{ content: ''; }}\n{passos}  55% {{ content: ''; }}\n  to {{ content: ''; }}\n}}\n"

MOV["decodifica"] = dict(  # digitação louca: cada letra embaralha como tela de hacker e bate no lugar
    letras=True, css=f"""
.segment {{
  filter: drop-shadow(0.04em 0.06em 0.08em rgba(0, 0, 0, 0.6));
}}
.word {{
  text-shadow: none;
}}
.letter {{
  display: inline-block;
  position: relative;
  --cine-giro: -10deg;
  @include declared.animation('cine-tecla', 'letter', $keyframes: ('cine-tecla', 'cine-embaralha-1', 'cine-embaralha-2', 'cine-embaralha-3'));
  @include declared.plays('letter', $entrance: cine-tecla {dur_letra('0.5s')} {atraso_letra('0.5s')} linear both);
}}
.letter:nth-child(even) {{
  --cine-giro: 8deg;
}}
.letter:nth-child(3n) {{
  --cine-giro: -4deg;
}}
.letter::after {{
  content: '';
  position: absolute;
  left: 50%;
  top: 0;
  translate: -50% 0;
  text-align: center;
  font-family: 'JetBrains Mono Variable', monospace;
  font-style: normal;
  font-weight: 700;
  font-size: 0.8em;
  line-height: 1.35em;
  color: #7CFFB2;
  -webkit-text-fill-color: #7CFFB2;
  text-shadow: 0 0 0.3em rgba(124, 255, 178, 0.6);
  animation: cine-embaralha-1 {dur_letra('0.5s')} {atraso_letra('0.5s')} linear both;
}}
.letter:nth-child(3n+2)::after {{
  animation-name: cine-embaralha-2;
}}
.letter:nth-child(3n)::after {{
  animation-name: cine-embaralha-3;
}}
""", kf="""
@keyframes cine-tecla {
  from { -webkit-text-fill-color: transparent; transform: none; }
  54.9% { -webkit-text-fill-color: transparent; transform: none; }
  55% { -webkit-text-fill-color: currentColor; transform: scale(1.6) rotate(var(--cine-giro)); }
  80% { transform: scale(0.94); }
  to { -webkit-text-fill-color: currentColor; transform: none; }
}
""" + _emb_kf(1) + _emb_kf(2) + _emb_kf(3))

MOV["neon"] = dict(  # letreiro de neon: o tubo apagado aparece fraco e acende piscando quando é dito
    css=f"""
.word {{
  text-shadow: 0 0 0.05em currentColor, 0 0 0.3em color-mix(in srgb, currentColor 55%, transparent), soft-drop-shadow(0.05, 0.32);
  @include declared.animation('cine-neon', 'word', $keyframes: ('cine-neon',));
  @include declared.plays('word', $entrance: cine-neon 0.75s var(--on-word-being-narrated-starts) linear both);
}}
{TAGS} {{
  text-shadow: 0 0 0.04em #FFFFFF, 0 0 0.16em var(--tscaps-tag-color, #FF4FD8), 0 0 0.45em var(--tscaps-tag-color, #FF4FD8),
    0 0 0.9em color-mix(in srgb, var(--tscaps-tag-color, #FF4FD8) 60%, transparent);
}}
""", kf="""
@keyframes cine-neon {
  0% { opacity: 0.14; }
  9% { opacity: 1; }
  13% { opacity: 0.2; }
  21% { opacity: 1; }
  25% { opacity: 0.35; }
  33% { opacity: 1; }
  52% { opacity: 0.8; }
  56% { opacity: 1; }
  100% { opacity: 1; }
}
""")

MOV["marcatexto"] = dict(  # as palavras pulam no lugar; um marca-texto risca atrás da palavra-chave
    css=f"""
.word {{
  @include declared.animation('cine-pula', 'word', $keyframes: ('cine-pula',));
  @include declared.plays('word', $entrance: cine-pula 0.4s var(--on-word-being-narrated-starts) {EASE_MOLA} both);
}}
{TAGS} {{
  background-image: linear-gradient(#FFE14D, #FFD21F);
  background-repeat: no-repeat;
  background-position: 0 62%;
  background-size: 100% 90%;
  padding: 0 0.16em;
  border-radius: 0.1em 0.28em 0.12em 0.3em;
  text-shadow: none;
  rotate: -1.5deg;
  @include declared.animation('cine-risca', 'word', $keyframes: ('cine-risca',));
  @include declared.plays('word', $entrance: cine-risca
    min(0.6s, calc(var(--on-segment-ends, 1s) - var(--on-word-being-narrated-starts)) * 0.6)
    var(--on-word-being-narrated-starts) cubic-bezier(0.6, 0, 0.3, 1) both);
}}
""", kf="""
@keyframes cine-pula {
  from { opacity: 0; transform: translateY(0.35em) scale(0.9); }
  40% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes cine-risca {
  from { opacity: 0; background-size: 0% 90%; color: #FFFFFF; }
  12% { opacity: 1; background-size: 0% 90%; color: #FFFFFF; }
  55% { color: #FFFFFF; }
  to { opacity: 1; background-size: 100% 90%; color: var(--tscaps-tag-color, #141414); }
}
""")

MOV["ziper"] = dict(  # letras alternadas entram de cima e de baixo e se fecham como um zíper
    letras=True, css=f"""
.word {{
  clip-path: inset(-0.32em -0.4em -0.14em -0.4em);
}}
.letter {{
  display: inline-block;
  --cine-lado: 1;
  @include declared.animation('cine-ziper', 'letter', $keyframes: ('cine-ziper',));
  @include declared.plays('letter', $entrance: cine-ziper {dur_letra('0.45s')}
    calc(var(--on-word-being-narrated-starts) + var(--letter-index) * 0.022s) {EASE} both);
}}
.letter:nth-child(even) {{
  --cine-lado: -1;
}}
""", kf="""
@keyframes cine-ziper {
  from { transform: translateY(calc(var(--cine-lado) * 1.7em)); }
  to { transform: none; }
}
""")


# ---------------- lote 5: destaques cinematográficos + saídas diferentes (vysmo/text MIT, animtext Apache-2.0)
_SURGE = f"""
.word {{
  @include declared.animation('cine-surge', 'word', $keyframes: ('cine-surge',));
  @include declared.plays('word', $entrance: cine-surge 0.45s var(--on-word-being-narrated-starts) {EASE} both);
}}
"""
_SURGE_KF = """
@keyframes cine-surge {
  from { opacity: 0; transform: translateY(0.28em); }
  to { opacity: 1; transform: none; }
}
"""
_TAG_TEMPO = "min({d}, calc(var(--on-segment-ends, 1s) - var(--on-word-being-narrated-starts)) * 0.85)"
_TAG_PSEUDO = ", ".join(t + "::before" for t in TAGS.split(", "))

MOV["holofote"] = dict(  # spotlightFocus: quando a palavra-chave é dita, o resto da frase apaga e um foco de luz acende atrás dela
    css=_SURGE + f"""
.segment:has(.word.emphasis:not(.word-not-narrated-yet), .word.entity:not(.word-not-narrated-yet),
  .word.number:not(.word-not-narrated-yet)) .word:not(.emphasis, .entity, .number) {{
  filter: brightness(0.42) saturate(0.6);
}}
{TAGS} {{
  isolation: isolate;
  @include declared.animation('cine-holofote', 'word', $keyframes: ('cine-holofote', 'cine-holofote-luz'));
  @include declared.plays('word', $entrance: cine-holofote {_TAG_TEMPO.format(d='0.7s')} var(--on-word-being-narrated-starts) {EASE} both);
}}
{_TAG_PSEUDO} {{
  content: '';
  position: absolute;
  inset: -0.7em -0.9em;
  z-index: -1;
  background: radial-gradient(closest-side, color-mix(in srgb, var(--tscaps-tag-color, #FFE6B8) 38%, transparent), transparent);
  animation: cine-holofote-luz {_TAG_TEMPO.format(d='0.9s')} var(--on-word-being-narrated-starts) {EASE} both;
}}
""", kf=_SURGE_KF + """
@keyframes cine-holofote {
  from { opacity: 0; transform: scale(1.18); }
  30% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes cine-holofote-luz {
  from { opacity: 0; transform: scale(0.3); }
  40% { opacity: 1; transform: scale(1.1); }
  to { opacity: 0.75; transform: none; }
}
""")

MOV["anamorfico"] = dict(  # lens flare anamórfico: uma risca de luz azul cruza a palavra-chave como lente de cinema
    css=_SURGE + f"""
{TAGS} {{
  @include declared.animation('cine-anamorfico', 'word', $keyframes: ('cine-anamorfico', 'cine-flare'));
  @include declared.plays('word', $entrance: cine-anamorfico {_TAG_TEMPO.format(d='0.6s')} var(--on-word-being-narrated-starts) {EASE} both);
}}
{_TAG_PSEUDO} {{
  content: '';
  position: absolute;
  left: 50%;
  top: 52%;
  width: 7em;
  height: 0.07em;
  translate: -50% -50%;
  z-index: 1;
  mix-blend-mode: screen;
  border-radius: 50%;
  background: linear-gradient(90deg, transparent, rgba(90, 170, 255, 0.55) 30%, #EAF6FF 50%, rgba(90, 170, 255, 0.55) 70%, transparent);
  box-shadow: 0 0 0.25em rgba(110, 185, 255, 0.9), 0 0 0.7em rgba(80, 150, 255, 0.5);
  animation: cine-flare {_TAG_TEMPO.format(d='1s')} var(--on-word-being-narrated-starts) cubic-bezier(0.2, 0.7, 0.3, 1) both;
}}
""", kf=_SURGE_KF + """
@keyframes cine-anamorfico {
  from { opacity: 0; transform: scaleX(1.25); letter-spacing: 0.06em; }
  25% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes cine-flare {
  from { opacity: 0; transform: scaleX(0.05); }
  22% { opacity: 1; transform: scaleX(1.1); }
  to { opacity: 0; transform: scaleX(1.5); }
}
""")

MOV["moeda"] = dict(  # coin-flip: a palavra-chave entra girando como moeda e assenta dourada
    css=_SURGE + f"""
.line {{
  perspective: 7em;
}}
{TAGS} {{
  backface-visibility: visible;
  @include declared.animation('cine-moeda', 'word', $keyframes: ('cine-moeda',));
  @include declared.plays('word', $entrance: cine-moeda {_TAG_TEMPO.format(d='0.9s')} var(--on-word-being-narrated-starts) cubic-bezier(0.3, 0.9, 0.3, 1) both);
}}
""", kf=_SURGE_KF + """
@keyframes cine-moeda {
  from { opacity: 0; transform: rotateY(-540deg) scale(0.55); }
  20% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
""")

MOV["pulsar"] = dict(  # heartbeat: a palavra-chave bate duas vezes como coração, com a luz pulsando junto
    letras=True, css=_SURGE + f"""
{TAGS} {{
  @include declared.animation('cine-pulsar', 'word', $keyframes: ('cine-pulsar',));
  @include declared.plays('word', $entrance: cine-pulsar {_TAG_TEMPO.format(d='1.1s')} var(--on-word-being-narrated-starts) linear both);
}}
""", kf=_SURGE_KF + """
@keyframes cine-pulsar {
  0% { opacity: 0; transform: scale(0.6); animation-timing-function: cubic-bezier(0.2, 0.9, 0.3, 1.3); }
  16% { opacity: 1; transform: scale(1.2); text-shadow: 0 0 0.5em var(--tscaps-tag-color, #FF5A7A); animation-timing-function: ease-out; }
  30% { transform: scale(1); text-shadow: 0 0 0.15em var(--tscaps-tag-color, #FF5A7A); animation-timing-function: ease-in; }
  42% { transform: scale(1.14); text-shadow: 0 0 0.45em var(--tscaps-tag-color, #FF5A7A); animation-timing-function: ease-out; }
  58% { transform: scale(1); }
  to { opacity: 1; transform: none; }
}
""")

MOV["fenda"] = dict(  # glitch slice: a palavra-chave chega fatiada, com faixas deslocadas e separação RGB, e se recompõe
    letras=True, css=_SURGE + f"""
{TAGS} {{
  @include declared.animation('cine-fenda', 'word', $keyframes: ('cine-fenda',));
  @include declared.plays('word', $entrance: cine-fenda {_TAG_TEMPO.format(d='0.55s')} var(--on-word-being-narrated-starts) linear both);
}}
""", kf=_SURGE_KF + """
@keyframes cine-fenda {
  0% { opacity: 0; clip-path: inset(-30% -20% -30% -20%); animation-timing-function: steps(1, end); }
  6% { opacity: 1; clip-path: inset(8% -20% 58% -20%); transform: translateX(-0.14em) skewX(-12deg);
       text-shadow: -0.07em 0 0 rgba(255, 40, 90, 0.9), 0.07em 0 0 rgba(0, 230, 255, 0.9); animation-timing-function: steps(1, end); }
  14% { clip-path: inset(52% -20% 12% -20%); transform: translateX(0.18em); animation-timing-function: steps(1, end); }
  22% { clip-path: inset(28% -20% 38% -20%); transform: translateX(-0.08em) skewX(8deg); animation-timing-function: steps(1, end); }
  30% { clip-path: inset(-30% -20% -30% -20%); transform: translateX(0.05em); animation-timing-function: steps(1, end); }
  38% { clip-path: inset(66% -20% -30% -20%); transform: translateX(-0.12em); animation-timing-function: steps(1, end); }
  46% { clip-path: inset(-30% -20% -30% -20%); transform: none; text-shadow: -0.02em 0 0 rgba(255, 40, 90, 0.6), 0.02em 0 0 rgba(0, 230, 255, 0.6); }
  to { opacity: 1; clip-path: inset(-30% -20% -30% -20%); transform: none; }
}
""")

# ---------------- saídas especiais (por palavra ou por letra; não só a frase inteira)
_FIM = "var(--on-segment-ends)"
SAIDA_ESP = {
    # doorClose: a frase se fecha como duas portas até uma linha no centro
    "portas": dict(css=f"""
.segment {{
  clip-path: inset(-1.2em -3em -1.2em -3em);
  @include declared.animation('cine-portas', 'segment', $keyframes: ('cine-portas',), $end: 'exit');
  @include declared.plays('segment', $exit: cine-portas exit.length(0.45s) exit.delay({_FIM}, 0.45s) cubic-bezier(0.7, 0, 0.3, 1) both);
}}
""", kf="""
@keyframes cine-portas {
  to { clip-path: inset(-1.2em 50% -1.2em 50%); }
}
"""),
    # flatten-y: cada palavra é esmagada e cai, uma depois da outra
    "achata": dict(css=f"""
.word {{
  transform-origin: 50% 100%;
  @include declared.animation('cine-achata', 'word', $keyframes: ('cine-achata',), $end: 'exit');
  @include declared.plays('word', $exit: cine-achata exit.length(0.34s)
    calc(#{{exit.delay({_FIM}, 0.34s)}} - (var(--word-count, 1) - 1 - var(--word-index, 0)) * 0.04s) cubic-bezier(0.6, -0.3, 0.74, 0.05) both);
}}
""", kf="""
@keyframes cine-achata {
  to { opacity: 0; transform: translateY(0.9em) scaleY(0.15); }
}
"""),
    # implode: as palavras afundam na tela girando de lado, de trás para frente
    "implode": dict(css=f"""
.word {{
  @include declared.animation('cine-implode', 'word', $keyframes: ('cine-implode',), $end: 'exit');
  @include declared.plays('word', $exit: cine-implode exit.length(0.36s)
    calc(#{{exit.delay({_FIM}, 0.36s)}} - var(--word-index, 0) * 0.04s) cubic-bezier(0.7, 0, 0.84, 0) both);
}}
""", kf="""
@keyframes cine-implode {
  to { opacity: 0; transform: translateX(-0.8em) skewX(-30deg) scale(0.2); }
}
"""),
    # twirl-scatter-tunnel: cada letra gira e encolhe como se fosse sugada por um túnel
    "tunel": dict(css=f"""
.letter {{
  display: inline-block;
  transform-origin: 50% 100%;
  @include declared.animation('cine-tunel', 'letter', $keyframes: ('cine-tunel',), $end: 'exit');
  @include declared.plays('letter', $exit: cine-tunel exit.length(0.32s)
    calc(#{{exit.delay({_FIM}, 0.32s)}} - (var(--letter-count, 1) - 1 - var(--letter-index, 0)) * 0.012s) cubic-bezier(0.55, 0, 1, 0.45) both);
}}
""", kf="""
@keyframes cine-tunel {
  to { opacity: 0; transform: rotate(420deg) scale(0.08); }
}
"""),
    # pinwheel-out: cada letra roda pelo canto e se fecha como catavento
    "catavento": dict(css=f"""
.letter {{
  display: inline-block;
  transform-origin: 100% 100%;
  @include declared.animation('cine-catavento', 'letter', $keyframes: ('cine-catavento',), $end: 'exit');
  @include declared.plays('letter', $exit: cine-catavento exit.length(0.32s)
    calc(#{{exit.delay({_FIM}, 0.32s)}} - (var(--letter-count, 1) - 1 - var(--letter-index, 0)) * 0.015s) cubic-bezier(0.55, 0, 1, 0.45) both);
}}
""", kf="""
@keyframes cine-catavento {
  to { opacity: 0; transform: rotate(300deg) scaleX(0.3); }
}
"""),
}

# ------------------------------------------------------------------ saídas (toda frase sai com estilo)
SAIDA = {
    "nevoa": ("from { } to { opacity: 0; filter: blur(0.18em); transform: scale(1.04); }", "0.4s", "ease-in"),
    "sobe": ("to { opacity: 0; transform: translateY(-0.35em); filter: blur(0.05em); }", "0.32s", "ease-in"),
    "recua": ("to { opacity: 0; transform: scale(0.94); filter: blur(0.08em); }", "0.4s", "ease-in"),
    "corte": ("to { opacity: 0; }", "0.12s", "linear"),
    "desliza": ("to { opacity: 0; transform: translateY(-0.3em); }", "0.3s", "ease-in"),
    "desliga": ("30% { opacity: 0.7; } 45% { opacity: 0.1; } 60% { opacity: 0.6; } to { opacity: 0; }", "0.35s", "linear"),
    "evapora": ("to { opacity: 0; filter: blur(0.22em); transform: translateY(-0.18em); }", "0.5s", "ease-in"),
}

# ------------------------------------------------------------------ fichas
CINE = [
    dict(id="veu", nome="Véu", categoria="magazine", mov="foco", saida="nevoa",
         tom=["cinematográfico", "elegante", "luxo", "storytelling"],
         quando="Abertura de filme: cada letra sai do desfoque enquanto é dita. Instrument Serif enorme e fina com destaque itálico champanhe. Storytelling premium, marca de luxo, falas pausadas.",
         descricao="Large, airy Instrument Serif in natural casing; every letter resolves out of a blur as it is spoken, and the punch word turns italic champagne gold. Cinematic title look for premium storytelling.",
         base=dict(fonte="instrument-serif", peso=400, tam=5.4, esp=-0.01, cor="#FFFFFF", espaco=0.14, alt=1.0),
         tag=dict(fonte="instrument-serif", peso=400, italico=True, escala=1.3, cor="#F1D7A1", fx="brilho")),
    dict(id="cortina", nome="Cortina", categoria="magazine", mov="cortina", saida="sobe",
         tom=["editorial", "negócios", "moda", "profissional"],
         quando="Editorial de revista: as palavras sobem por trás de uma borda invisível, em cascata, quando a frase entra. Archivo pesada + Bodoni itálica. Marca pessoal, moda, negócios com estética.",
         descricao="Heavy Archivo sans; words lift into view from behind an invisible line edge, one after another, as the caption opens, and the punch word is a tall italic Bodoni Moda. Editorial line-lift look.",
         base=dict(fonte="archivo", peso=800, tam=4.6, esp=-0.03, cor="#FFFFFF"),
         tag=dict(fonte="bodoni-moda", peso=600, italico=True, escala=1.35, cor="#FFD6A0")),
    dict(id="trailer", nome="Trailer", categoria="classic", mov="dolly", saida="recua",
         tom=["épico", "cinematográfico", "dramático", "documentário"],
         quando="Trailer de cinema: a frase inteira vem de um dolly-in lento e desfocado. Cinzel romana espaçada com destaque dourado. Épico, histórico, esporte, virada dramática, fé.",
         descricao="Spaced Cinzel Roman capitals that arrive in a slow, blurred dolly-in like a film trailer card; spoken words brighten and the punch word turns antique gold. Epic, cinematic look.",
         base=dict(fonte="cinzel", peso=500, tam=3.9, esp=0.14, caixa="uppercase", cor="#F5EEE0", espaco=0.2),
         tag=dict(fonte="cinzel", peso=800, escala=1.15, cor="#E0B35A", fx="brilho", caixa="uppercase", esp=0.1),
         max_chars=22),
    dict(id="convergir", nome="Convergir", categoria="magazine", mov="convergir", saida="nevoa",
         tom=["moda", "beleza", "luxo", "minimalista"],
         quando="Moda e beleza: as letras chegam espalhadas e se juntam na palavra (tracking-in). Italiana fina em versal com destaque Bodoni itálico. Perfume, joia, editorial de beleza.",
         descricao="Hairline Italiana capitals whose letters arrive spread apart and converge into each word as it is spoken (tracking-in); the punch word is a large italic Bodoni Moda. Fashion and beauty editorial look.",
         base=dict(fonte="italiana", peso=400, tam=4.4, esp=0.06, caixa="uppercase", cor="#FFFFFF", espaco=0.22),
         tag=dict(fonte="bodoni-moda", peso=500, italico=True, escala=1.4, cor="#F4C9C0", caixa="none", esp=0, respiro=0.14),
         max_chars=22),
    dict(id="virada", nome="Virada", categoria="magazine", mov="virada", saida="corte",
         tom=["dramático", "opinião", "editorial", "virada"],
         quando="Cada letra tomba de cima em 3D, como placa de aeroporto de luxo. Bodoni Moda versal com destaque itálico vermelho. Opinião forte, revelação, conteúdo de impacto chique.",
         descricao="Bodoni Moda capitals whose letters flip down from the top in 3D as each word is spoken; the punch word turns into a red italic. Dramatic high-fashion flip reveal.",
         base=dict(fonte="bodoni-moda", peso=700, tam=4.4, esp=0.02, caixa="uppercase", cor="#FFFFFF", espaco=0.16),
         tag=dict(fonte="bodoni-moda", peso=600, italico=True, escala=1.2, cor="#FF4D5E", caixa="none")),
    dict(id="rolagem", nome="Rolagem", categoria="viral", mov="rolagem", saida="corte",
         tom=["viral", "impacto", "esporte", "notícia"],
         quando="Manchete que rola: letras sobem de dentro da palavra, como letreiro mecânico. League Gothic alta com destaque Instrument Serif itálico. Viral elegante, esporte, notícia, gancho.",
         descricao="Tall League Gothic capitals whose letters roll up from inside each word as it is spoken, like a mechanical headline; the punch word is a big italic Instrument Serif in warm yellow. Viral but refined.",
         base=dict(fonte="league-gothic", peso=400, tam=6.6, esp=0.02, caixa="uppercase", cor="#FFFFFF", alt=0.98),
         tag=dict(fonte="instrument-serif", peso=400, italico=True, escala=1.0, cor="#FFE27A", caixa="none", respiro=0.12)),
    dict(id="neblina", nome="Neblina", categoria="classic", mov="neblina", saida="nevoa",
         tom=["calmo", "poético", "afetivo", "reflexivo"],
         quando="Poético: cada palavra sai da névoa, larga e desfocada, e assenta. Cormorant clássica com destaque itálico rosé. Reflexão, poesia, casamento, falas lentas e emocionais.",
         descricao="Classic Cormorant serif; each word drifts out of a wide, soft haze as it is spoken and settles sharp, with the punch word in rosy italic. Poetic, emotional look for slow speech.",
         base=dict(fonte="cormorant", peso=600, tam=5.0, cor="#FBF5EE"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.25, cor="#F2B8B0", fx="brilho")),
    dict(id="assinatura", nome="Assinatura", categoria="magazine", mov="assinatura", saida="sobe",
         tom=["luxo", "afetivo", "marca", "elegante"],
         quando="A palavra-chave se escreve à mão, da esquerda para a direita, numa caligrafia fina. Outfit leve espaçada. Marca de luxo, casamento, confeitaria, assinatura de marca.",
         descricao="Light, spaced Outfit capitals that rise softly as spoken; the punch word is written out left to right in a fine Great Vibes signature script in gold. Elegant handwritten reveal.",
         base=dict(fonte="outfit", peso=300, tam=3.6, esp=0.16, caixa="uppercase", cor="#FFFFFF", espaco=0.2),
         tag=dict(fonte="great-vibes", peso=400, escala=2.0, cor="#F0CF8E", caixa="none", esp=0, respiro=0.16, fx="brilho"),
         max_chars=22),
    dict(id="prisma", nome="Prisma", categoria="viral", mov="prisma", saida="corte",
         tom=["tech", "música", "jovem", "noite"],
         quando="Separação cromática: vermelho e ciano se abrem e colapsam em cada palavra. Unbounded larga com destaque Instrument Serif itálico. Tech, música eletrônica, moda jovem, noite.",
         descricao="Wide Unbounded sans; each spoken word snaps in through a red/cyan chromatic split that collapses into place, and the punch word is a large italic Instrument Serif. Electric, editorial-tech look.",
         base=dict(fonte="unbounded", peso=700, tam=3.7, esp=-0.02, caixa="uppercase", cor="#FFFFFF"),
         tag=dict(fonte="instrument-serif", peso=400, italico=True, escala=1.45, cor="#9CF6FF", caixa="none", respiro=0.12),
         max_chars=22),
    dict(id="orbita", nome="Órbita", categoria="modern", mov="orbita", saida="recua",
         tom=["tech", "startup", "produto", "moderno"],
         quando="As palavras giram de perfil para frente em 3D, em cascata. Syne com destaque Gloock. Tech, startup, lançamento de produto, design.",
         descricao="Syne sans whose words swing round from profile in 3D, one after another, as the caption opens; the punch word turns into a bold Gloock serif in lilac. Modern product-launch look.",
         base=dict(fonte="syne", peso=700, tam=4.4, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="gloock", peso=400, escala=1.3, cor="#C9B6FF")),
    dict(id="estrondo", nome="Estrondo", categoria="viral", mov="estrondo", saida="corte", contorno=True,
         tom=["impacto", "fitness", "esporte", "venda"],
         quando="Cada palavra cai da câmera com desfoque de movimento. Big Shoulders condensada com destaque Abril Fatface. Fitness, esporte, motivação agressiva, venda.",
         descricao="Condensed Big Shoulders Display capitals with an outline; every word slams in from the camera with motion blur, and the punch word becomes a heavy Abril Fatface in hot orange. High-impact look.",
         base=dict(fonte="big-shoulders-display", peso=800, tam=5.6, esp=0.01, caixa="uppercase", cor="#FFFFFF", sep="contorno"),
         tag=dict(fonte="abril-fatface", peso=400, escala=1.1, cor="#FF8A3D", caixa="uppercase")),
    dict(id="varredura", nome="Varredura", categoria="modern", mov="varredura", saida="sobe",
         tom=["profissional", "tutorial", "corporativo", "explicação"],
         quando="Cada linha é revelada por uma cortina da esquerda para a direita. Space Grotesk com destaque manuscrito Yellowtail. Explicação, corporativo moderno, criador organizado.",
         descricao="Space Grotesk sans; each line is unveiled by a soft wipe from the left as the caption opens, and the punch word is a warm Yellowtail script. Clean, modern wipe look.",
         base=dict(fonte="space-grotesk", peso=600, tam=4.4, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="yellowtail", peso=400, escala=1.45, cor="#FFC36B", respiro=0.14)),
    dict(id="queda", nome="Queda", categoria="viral", mov="queda", saida="sobe",
         tom=["humor", "criador", "jovem", "leve"],
         quando="As letras caem girando e assentam com mola, divertidas mas chiques. Outfit pesada com destaque Cormorant itálico. Criador leve, humor, receitas, rotina.",
         descricao="Heavy Outfit sans whose letters tumble down and spring into place as each word is spoken; the punch word is a large italic Cormorant in coral. Playful yet polished look.",
         base=dict(fonte="outfit", peso=800, tam=4.6, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.4, cor="#FF8F7A")),
    dict(id="eco", nome="Eco", categoria="viral", mov="eco", saida="corte",
         tom=["viral", "música", "urbano", "motivação"],
         quando="Cada palavra sobe deixando rastros que se recolhem nela (eco empilhado). Archivo itálica black com destaque Allura. Música, urbano, motivação, edits de impacto.",
         descricao="Black italic Archivo capitals; each word rises trailing stacked echoes that fold back into it, and the punch word becomes a sweeping Allura script in lime. Music-video echo look.",
         base=dict(fonte="archivo", peso=900, italico=True, tam=4.6, esp=-0.02, caixa="uppercase", cor="#FFFFFF"),
         tag=dict(fonte="allura", peso=400, escala=1.9, cor="#D7FF6B", caixa="none", respiro=0.16)),
]

CINE += [  # lote 3: a família do véu
    dict(id="lume", nome="Lume", categoria="magazine", mov="lume", saida="evapora",
         tom=["luxo", "afetivo", "storytelling", "elegante"],
         quando="Irmão do véu: cada letra nasce de um clarão de luz quente e esfria até a cor. Cormorant grande com destaque itálico âmbar. Luxo, casamento, joalheria, momentos emocionantes.",
         descricao="Large Cormorant serif in natural casing; every letter is born from a warm flash of light and cools into colour as it is spoken, and the punch word turns italic amber with a glow. Luminous cinematic title look.",
         base=dict(fonte="cormorant", peso=500, tam=5.8, esp=-0.01, cor="#FFF8EE", espaco=0.14, alt=1.0),
         tag=dict(fonte="cormorant", peso=600, italico=True, escala=1.3, cor="#FFC978", fx="brilho")),
    dict(id="brisa", nome="Brisa", categoria="magazine", mov="brisa", saida="nevoa",
         tom=["moda", "viagem", "leve", "elegante"],
         quando="Irmão do véu: as letras chegam com o vento, da direita, inclinadas e desfocadas. Bodoni Moda fina com destaque itálico azul-céu. Viagem, moda, verão, lifestyle leve e chique.",
         descricao="Light Bodoni Moda in natural casing; letters drift in on a breeze from the right, slanted and blurred, settling as each word is spoken, with the punch word in sky-blue italic. Airy fashion and travel look.",
         base=dict(fonte="bodoni-moda", peso=400, tam=5.0, esp=-0.01, cor="#FFFFFF", espaco=0.14, alt=1.02),
         tag=dict(fonte="bodoni-moda", peso=500, italico=True, escala=1.3, cor="#BFE3FF", fx="brilho")),
    dict(id="cristal", nome="Cristal", categoria="magazine", mov="cristal", saida="recua",
         tom=["luxo", "beleza", "produto", "minimalista"],
         quando="Irmão do véu: cada letra vem de perto da câmera e pousa em foco, como cristal assentando. Italiana grande com destaque Instrument Serif itálico perolado. Beleza, perfume, produto premium.",
         descricao="Large hairline Italiana in natural casing; each letter falls from close to the camera into sharp focus as it is spoken, and the punch word is a pearly italic Instrument Serif. Crisp depth-of-field look for beauty and premium products.",
         base=dict(fonte="italiana", peso=400, tam=5.4, esp=0.01, cor="#FFFFFF", espaco=0.16, alt=1.02),
         tag=dict(fonte="instrument-serif", peso=400, italico=True, escala=1.35, cor="#F3E6FF", fx="brilho")),
    dict(id="miragem", nome="Miragem", categoria="magazine", mov="miragem", saida="evapora",
         tom=["cinematográfico", "viagem", "misterioso", "documentário"],
         quando="Irmão do véu: as letras se erguem esticadas do chão, como calor no asfalto, e assentam. Fraunces leve com destaque itálico terracota. Viagem, deserto, documentário, narrativa misteriosa.",
         descricao="Light Fraunces serif; letters rise stretched from the baseline like heat haze and settle as each word is spoken, with the punch word in terracotta italic. Warm, cinematic mirage look.",
         base=dict(fonte="fraunces", peso=300, tam=5.2, esp=-0.02, cor="#FFF4EA", espaco=0.14, alt=1.02),
         tag=dict(fonte="fraunces", peso=600, italico=True, escala=1.28, cor="#FF9F7A", fx="brilho")),
    dict(id="murmurio", nome="Murmúrio", categoria="classic", mov="murmurio", saida="nevoa",
         tom=["calmo", "documentário", "narração", "reflexivo"],
         quando="Irmão do véu: cada palavra acende do meio para as pontas, saindo do desfoque. EB Garamond grande com destaque itálico dourado. Narração, documentário, reflexão, podcast intimista.",
         descricao="Large EB Garamond in natural casing; each word lights up from its centre outwards, out of a soft blur, as it is spoken, and the punch word is an italic antique gold. Quiet, literary cinematic look.",
         base=dict(fonte="eb-garamond", peso=500, tam=5.2, esp=-0.01, cor="#F7F0E4", espaco=0.14, alt=1.02),
         tag=dict(fonte="eb-garamond", peso=600, italico=True, escala=1.28, cor="#E4BE74", fx="brilho")),
]

CINE += [  # lote 4: sem desfoque
    dict(id="reluz", nome="Reluz", categoria="magazine", mov="reluz", saida="desliza",
         tom=["luxo", "brilho", "joia", "premium"],
         quando="Vem com brilho: a palavra-chave é ouro de verdade, um reflexo de luz passa por ela e uma estrela pisca no canto. Archivo limpa + Bodoni itálica dourada. Joias, luxo, lançamento, conquista, preço premium.",
         descricao="Clean Archivo sans that rises word by word; the punch word is a gold italic Bodoni Moda with a metallic light sweep gliding across it and a four-point star twinkling at its corner. Jewellery-ad shine look.",
         base=dict(fonte="archivo", peso=700, tam=4.6, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="bodoni-moda", peso=700, italico=True, escala=1.4, cor="#E9C46A", respiro=0.14)),
    dict(id="decodifica", nome="Decodifica", categoria="viral", mov="decodifica", saida="corte",
         tom=["tech", "hacker", "games", "viral", "mistério"],
         quando="Digitação louca: cada letra embaralha em símbolos verdes como tela de hacker e bate no lugar girando. JetBrains Mono contra Instrument Serif itálica. Tech, IA, games, segredo revelado, gancho viral.",
         descricao="JetBrains Mono code type where every letter scrambles through green glyphs like a hacker terminal and then slams into place with a tilt as it is spoken; the punch word decodes into a large italic Instrument Serif. Crazy-typing decode look.",
         base=dict(fonte="jetbrains-mono", peso=700, tam=4.0, esp=-0.03, cor="#FFFFFF", espaco=0.16),
         tag=dict(fonte="instrument-serif", peso=400, italico=True, escala=1.55, cor="#7CFFB2", respiro=0.12),
         fala="cor", cor_fala="#FFFFFF", max_chars=22),
    dict(id="neon", nome="Neon", categoria="viral", mov="neon", saida="desliga",
         tom=["noite", "bar", "música", "festa", "romântico"],
         quando="Letreiro de neon: o tubo apagado aparece fraco e acende piscando quando a palavra é dita; a palavra-chave é neon rosa manuscrito. Outfit fina + Yellowtail. Noite, bar, festa, música, encontro romântico.",
         descricao="Thin spaced Outfit capitals glowing white like neon tubes that sit faintly unlit and flicker on as each word is spoken; the punch word is a hot-pink neon Yellowtail script. Neon-sign look.",
         base=dict(fonte="outfit", peso=300, tam=3.9, esp=0.12, caixa="uppercase", cor="#F4FBFF", espaco=0.2),
         tag=dict(fonte="yellowtail", peso=400, escala=1.75, cor="#FF4FD8", caixa="none", esp=0, respiro=0.16),
         cor_apoio="#7FE9FF", max_chars=22),
    dict(id="marcatexto", nome="Marca-texto", categoria="modern", mov="marcatexto", saida="desliza",
         tom=["educação", "dica", "tutorial", "criador", "estudo"],
         quando="Caderno chique: as palavras pulam no lugar e um marca-texto amarelo risca atrás da palavra-chave, escrita em serifa itálica preta. Manrope + Instrument Serif. Dicas, estudo, tutorial, lista, criador didático.",
         descricao="Bold Manrope words that spring into place as spoken; a yellow highlighter swipes behind the punch word, which is set in a black italic Instrument Serif. Smart study-notes look for tips and tutorials.",
         base=dict(fonte="manrope", peso=800, tam=4.4, esp=-0.03, cor="#FFFFFF"),
         tag=dict(fonte="instrument-serif", peso=400, italico=True, escala=1.35, cor="#141414", respiro=0.12),
         cor_apoio="#FFE14D"),
    dict(id="ziper", nome="Zíper", categoria="viral", mov="ziper", saida="corte",
         tom=["impacto", "moda", "urbano", "viral"],
         quando="Zíper: as letras alternadas entram de cima e de baixo e se fecham num estalo. Space Grotesk versal pesada + Cormorant itálica. Moda urbana, lançamento, viral com estilo, ritmo rápido.",
         descricao="Heavy Space Grotesk capitals whose alternate letters shoot in from above and below and snap shut like a zipper as each word is spoken; the punch word is a large italic Cormorant in electric blue. Snappy, stylish look.",
         base=dict(fonte="space-grotesk", peso=700, tam=4.6, esp=-0.02, caixa="uppercase", cor="#FFFFFF"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.35, cor="#6FB6FF", caixa="none", respiro=0.12)),
]

CINE += [  # lote 5: destaques cinematográficos + saídas diferentes
    dict(id="holofote", nome="Holofote", categoria="magazine", mov="holofote", saida="portas",
         tom=["dramático", "palestra", "revelação", "storytelling"],
         quando="Quando a palavra-chave é dita, o resto da frase apaga e um foco de luz acende atrás dela; a frase sai se fechando como duas portas. Outfit + Apple Garamond itálica. Revelação, palestra, storytelling, frase de efeito.",
         descricao="Outfit sans that rises word by word; when the punch word is spoken the rest of the caption dims and a warm spotlight blooms behind the italic Garamond keyword. The caption exits by closing like two doors to a line. Stage-spotlight look.",
         base=dict(fonte="outfit", peso=600, tam=4.4, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.4, cor="#FFE6B8", fx="brilho")),
    dict(id="anamorfico", nome="Anamórfico", categoria="magazine", mov="anamorfico", saida="achata",
         tom=["cinematográfico", "tech", "épico", "trailer"],
         quando="Lens flare de cinema: uma risca de luz azul cruza a palavra-chave quando ela entra; na saída as palavras são esmagadas e caem uma a uma. Archivo + Apple Garamond itálica. Trailer, tech, sci-fi, lançamento épico.",
         descricao="Archivo sans rising word by word; as the punch word lands, a blue anamorphic lens-flare streak flashes across it like a film lens, and on exit every word squashes flat and drops in turn. Blockbuster-trailer look.",
         base=dict(fonte="archivo", peso=700, tam=4.4, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.4, cor="#DCEFFF", fx="brilho")),
    dict(id="moeda", nome="Moeda", categoria="viral", mov="moeda", saida="implode",
         tom=["dinheiro", "finanças", "vendas", "negócios"],
         quando="A palavra-chave entra girando como moeda e assenta dourada; na saída as palavras afundam na tela de trás para frente. Space Grotesk + Apple Garamond itálica dourada. Dinheiro, finanças, preço, vendas, resultado.",
         descricao="Space Grotesk sans rising word by word; the punch word spins in like a flipped coin and lands in gold italic Garamond, and on exit the words implode into the screen from last to first. Money-and-results look.",
         base=dict(fonte="space-grotesk", peso=600, tam=4.4, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.45, cor="#F2C45A", fx="brilho")),
    dict(id="pulsar", nome="Pulsar", categoria="viral", mov="pulsar", saida="tunel",
         tom=["emoção", "amor", "fitness", "motivação"],
         quando="A palavra-chave bate duas vezes como um coração, com a luz pulsando junto; na saída cada letra gira e é sugada como num túnel. Outfit pesada + Apple Garamond itálica vermelha. Amor, emoção, fitness, motivação.",
         descricao="Heavy Outfit sans rising word by word; the punch word lands with a double heartbeat and a pulsing glow in red italic Garamond, and on exit every letter twirls and shrinks away as if pulled into a tunnel. Emotional heartbeat look.",
         base=dict(fonte="outfit", peso=800, tam=4.4, esp=-0.02, cor="#FFFFFF"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.45, cor="#FF5A7A")),
    dict(id="fenda", nome="Fenda", categoria="viral", mov="fenda", saida="catavento",
         tom=["tech", "games", "música", "urbano"],
         quando="A palavra-chave chega fatiada em faixas deslocadas com separação RGB e se recompõe; na saída cada letra roda pelo canto como catavento. Unbounded + Apple Garamond itálica. Tech, games, música eletrônica, edits urbanos.",
         descricao="Wide Unbounded capitals rising word by word; the punch word glitches in as offset horizontal slices with an RGB split before snapping whole in italic Garamond, and on exit each letter pinwheels away from its corner. Glitch-slice look.",
         base=dict(fonte="unbounded", peso=700, tam=3.7, esp=-0.02, caixa="uppercase", cor="#FFFFFF"),
         tag=dict(fonte="cormorant", peso=700, italico=True, escala=1.5, cor="#B9F3FF", caixa="none"),
         max_chars=22),
]


def css_cine(m):
    b, t, mv = m["base"], m["tag"], MOV[m["mov"]]
    usa = ["segment-typography", "word-layout", "soft-drop-shadow"] + (["text-stroke"] if b.get("sep") == "contorno" else [])
    css = "@use '../_lib/animation/declared';\n@use '../_lib/animation/exit';\n"
    css += "".join(f"@use '../_lib/{u}' as *;\n" for u in usa)
    sombra = "soft-drop-shadow(0.05, 0.32)"
    css += f"""
/* {m['nome']} — movimento "{m['mov']}". Gerado por modelos-premium/cinematicos.py. */
.segment {{
  @include segment-typography(
    $font-family: '{FAMILIA[b['fonte']]}',
    $font-size: {b['tam']}cqh,
    $font-weight: {b['peso']},
    $font-style: {'italic' if b.get('italico') else 'normal'},
    $letter-spacing: {b.get('esp', 0)}em,
    $line-height: {b.get('alt', 1.08)}em,
    $text-transform: {b.get('caixa', 'none')},
  );
""" + KERNING + f"""}}

.line {{
  display: block;
  position: relative;
}}

.line + .line {{
  margin-top: var(--tscaps-line-spacing, 0em);
}}

.word {{
  @include word-layout({b.get('espaco', 0.12)}em);
  position: relative;
  text-shadow: {sombra};
"""
    if b.get("sep") == "contorno":
        css += "  @include text-stroke(0.07em, var(--tscaps-outline-color, #000000));\n"
    css += "}\n"
    css += f"\n.word.accent {{\n  color: var(--tscaps-accent-color, {m.get('cor_apoio', t['cor'])});\n}}\n"
    css += f"""
/* Contraste de fonte na palavra que carrega a frase. */
{TAGS} {{
  font-family: var(--tscaps-tag-font-family, '{FAMILIA[t['fonte']]}');
  font-weight: {t['peso']};
  font-style: {'italic' if t.get('italico') else 'normal'};
  font-size: calc(1em * var(--tscaps-tag-font-scale, {t['escala']}));
  text-transform: {t.get('caixa', 'none')};
  letter-spacing: {t.get('esp', 0)}em;
  color: var(--tscaps-tag-color, {t['cor']});
  margin: 0 calc(var(--tscaps-word-spacing, {b.get('espaco', 0.12)}em) + {t.get('respiro', 0.1)}em);
"""
    if t.get("fx") == "brilho":
        css += (f"  text-shadow: 0 0 0.06em var(--tscaps-tag-color, {t['cor']}), "
                f"0 0 0.42em color-mix(in srgb, var(--tscaps-tag-color, {t['cor']}) 50%, transparent), {sombra};\n")
    if b.get("sep") == "contorno":
        css += "  -webkit-text-stroke: 0;\n  paint-order: normal;\n"
    css += "}\n"
    css += mv["css"]
    # saída da frase
    if m["saida"] in SAIDA_ESP:
        e = SAIDA_ESP[m["saida"]]
        return css + e["css"] + mv["kf"] + e["kf"]
    kf, dur, ease = SAIDA[m["saida"]]
    css += f"""
.segment {{
  @include declared.animation('cine-saida-{m['saida']}', 'segment', $keyframes: ('cine-saida-{m['saida']}',), $end: 'exit');
  @include declared.plays('segment', $exit: cine-saida-{m['saida']} exit.length({dur}) exit.delay(var(--on-segment-ends), {dur}) {ease} both);
}}
"""
    css += mv["kf"] + f"\n@keyframes cine-saida-{m['saida']} {{\n  {kf.replace('from { } ', '')}\n}}\n"
    return css


def gerar_cine():
    ids = []
    for m in map(padrao_serifa, CINE):
        d = os.path.join(TPL, m["id"])
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "style.scss"), "w").write(css_cine(m))
        j = json_de({**m, "mov": {}})
        if MOV[m["mov"]].get("letras"):
            j["rendering"] = {"splitWordsIntoLetters": True}
        open(os.path.join(d, "template.json"), "w").write(json.dumps(j, ensure_ascii=False, indent=2) + "\n")
        ids.append(m["id"])
    return ids


if __name__ == "__main__":
    print(" ".join(gerar_cine()))
