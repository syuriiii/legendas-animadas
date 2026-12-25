#!/usr/bin/env python3
"""Lote 6: HOLLYWOOD e ÍCONES — 10 efeitos de cinema (fogo, raio, laser, terror...) e 10 em que a palavra-chave
já vem com o ícone animado junto (bomba, foguete, coroa, disco voador...).

Movimentos escritos aqui. Ideias (não código) de repositórios MIT: ChrisBuilds/terminaltexteffects (burn, thunderstorm,
laseretch, unstable), codrops/TextCharacterAnimations (Filament) e Fats403/remotion-captions-kit (KineticSlam).
Ícones: Fluent Emoji Flat, da Microsoft (MIT, microsoft/fluentui-emoji), em _assets/icone-*.svg (ver icones.py).
Fogo, raio e sangue são desenhos próprios. Fontes novas: Creepster, Limelight, Orbitron e Black Ops One (OFL).

Mini-linguagem dos blocos abaixo (só para não repetir texto):
  @TAG / @ANTES / @DEPOIS / @LETRA  a palavra-chave, seu ::before, seu ::after e suas letras
  @S          instante em que a palavra é dita          @D(0.7s)  duração que nunca passa do fim da frase
  @TOCA word nome 0.7s atraso curva [kf extra, kf extra]; declara e toca a animação principal do elemento
"""
import re

from cinematicos import EASE, EASE_MOLA, MOV, CINE, TAGS

S = "var(--on-word-being-narrated-starts)"
_T = TAGS.split(", ")


def _x(css):
    # letra não tem saída própria no editor, mas a animação dela também passa por declared.plays
    def letra(m):
        nomes = ", ".join(f"'{n}'" for n in re.findall(r"\bhw-[\w-]+", m.group(2)))
        return (f"{m.group(1)}@include declared.animation('letra', 'letter', $keyframes: ({nomes},));\n"
                f"  @include declared.plays('letter', $entrance: ({m.group(2)}));")
    css = re.sub(r"(@LETRA \{[^}]*?)\banimation: ([^;]+);", letra, css)
    css = css.replace("@ANTES", ", ".join(t + "::before" for t in _T))
    css = css.replace("@DEPOIS", ", ".join(t + "::after" for t in _T))
    css = css.replace("@LETRA", ", ".join(t + " .letter" for t in _T)).replace("@TAG", TAGS)

    def toca(m):
        el, nome, resto, extra = m.group(1), m.group(2), m.group(3), m.group(4) or ""
        kfs = ", ".join(f"'{k.strip()}'" for k in [nome, *extra.split(",")] if k.strip())
        return (f"@include declared.animation('{nome}', '{el}', $keyframes: ({kfs},));\n"
                f"  @include declared.plays('{el}', $entrance: {nome} {resto.strip()} both);")
    css = re.sub(r"@TOCA (\w+) ([\w-]+) ([^\[;]+)(?:\[([^\]]*)\])?;", toca, css)
    css = re.sub(r"@D\(([\d.]+s)\)", rf"min(\1, calc(var(--on-segment-ends, 1s) - {S}) * 0.85)", css)
    return css.replace("@S", S).replace("@MOLA", EASE_MOLA).replace("@EASE", EASE)


def mov(nome, css, kf, letras=False):
    MOV[nome] = dict(letras=letras, css=_x(css), kf=kf)


# ------------------------------------------------------------------ entradas das palavras comuns
BATE = """
.word {
  @TOCA word hw-bate 0.3s @S cubic-bezier(0.2, 0.9, 0.25, 1.15);
}
"""
BATE_KF = """
@keyframes hw-bate {
  from { opacity: 0; transform: scale(1.7); }
  45% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
"""
PULA = """
.word {
  @TOCA word hw-pula 0.42s @S @MOLA;
}
"""
PULA_KF = """
@keyframes hw-pula {
  from { opacity: 0; transform: translateY(0.45em) scale(0.8); }
  35% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
"""
PISCA = """
.word {
  @TOCA word hw-pisca 0.4s @S linear;
}
"""
PISCA_KF = """
@keyframes hw-pisca {
  0% { opacity: 0; }
  15% { opacity: 1; }
  28% { opacity: 0.15; }
  45% { opacity: 1; }
  58% { opacity: 0.45; }
  to { opacity: 1; }
}
"""
# ícone ao lado da palavra: a palavra abre espaço, então nunca cobre a vizinha nem a linha de cima
AO_LADO = """
@TAG {
  padding-left: 1.12em;
}
@ANTES {
  content: '';
  position: absolute;
  left: 0;
  top: 50%;
  width: 1em;
  height: 1em;
  margin-top: -0.5em;
  background-position: center;
  background-size: contain;
  background-repeat: no-repeat;
  filter: drop-shadow(0 0.04em 0.06em rgba(0, 0, 0, 0.55));
}
"""

# ================================================================== CINEMA
mov("chamas", BATE + """
@TAG {
  isolation: isolate;
  text-shadow: none;
  padding-top: 0.62em;
  @TOCA word hw-chamas @D(0.6s) @S @EASE [hw-labareda, hw-fagulha, hw-brasa];
}
@LETRA {
  display: inline-block;
  padding-top: 0.32em;  /* o fundo recortado pela letra precisa cobrir o acento (Í, Ã, Ó) */
  margin-top: -0.32em;
  color: transparent;
  background: linear-gradient(0deg, #FFFFFF 10%, #FFF7B8 45%, #FFD84A 80%) 0 0 / 100% 180%;
  -webkit-background-clip: text;
  background-clip: text;
  filter: drop-shadow(0 0 0.025em #4A0500) drop-shadow(0 0 0.035em #4A0500) drop-shadow(0 0 0.06em #7A0C00);
  animation: hw-brasa 0.5s calc(@S + var(--letter-index) * -0.13s) ease-in-out infinite alternate;
}
@ANTES {
  content: '';
  position: absolute;
  left: -0.4em;
  right: -0.4em;
  bottom: -0.12em;
  height: 1.85em;
  z-index: -1;
  background: url('asset:icone-chama') 0 100% / 1.5em 100% repeat-x;
  -webkit-mask: radial-gradient(52% 56% at 50% 46%, #000 48%, transparent);
  mask: radial-gradient(52% 56% at 50% 46%, #000 48%, transparent);
  filter: drop-shadow(0 0 0.14em rgba(255, 80, 0, 0.8));
  transform-origin: 50% 100%;
  animation: hw-labareda 0.9s calc(@S - 0.05s) linear infinite;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: 12%;
  bottom: 0.4em;
  width: 0.05em;
  height: 0.05em;
  border-radius: 50%;
  color: #FFC247;
  background: currentColor;
  box-shadow: 0.5em 0.2em, 0.9em -0.3em 0 0.01em, 1.3em 0.1em, 1.75em -0.4em, 0.25em -0.5em, 1.1em 0.35em 0 0.012em, 2em 0.05em;
  animation: hw-fagulha 1.1s @S ease-out infinite;
}
""", BATE_KF + """
@keyframes hw-chamas {
  from { opacity: 0; transform: translateY(0.4em) scaleY(0.4); }
  30% { opacity: 1; transform: translateY(-0.05em) scaleY(1.15); }
  to { opacity: 1; transform: none; }
}
@keyframes hw-labareda {
  0% { transform: scaleY(0.75); background-position-x: 0; }
  25% { transform: scaleY(1.08); }
  50% { transform: scaleY(0.86); }
  75% { transform: scaleY(1.14); }
  to { transform: scaleY(0.75); background-position-x: 1.5em; }
}
@keyframes hw-fagulha {
  from { opacity: 0; transform: none; }
  15% { opacity: 1; }
  to { opacity: 0; transform: translate(0.25em, -1.5em); }
}
@keyframes hw-brasa {
  from { background-position: 0 40%; }
  to { background-position: 0 85%; }
}
""", letras=True)

mov("raio", BATE + """
@TAG {
  isolation: isolate;
  text-shadow: 0 0 0.05em #FFFFFF, 0 0 0.25em #5CC8FF, 0 0 0.7em rgba(60, 140, 255, 0.9);
  @TOCA word hw-raio @D(0.8s) @S linear [hw-descarga, hw-clarao];
}
@ANTES {
  content: '';
  position: absolute;
  left: 50%;
  bottom: 0.55em;
  width: 1.5em;
  height: 3.4em;
  margin-left: -0.75em;
  z-index: -1;
  background: url('asset:icone-raio') center bottom / contain no-repeat;
  filter: drop-shadow(0 0 0.1em #7FD6FF) drop-shadow(0 0 0.4em #2E8BFF);
  transform-origin: 50% 100%;
  animation: hw-descarga @D(0.9s) calc(@S - 0.06s) linear both;
}
@DEPOIS {
  content: '';
  position: absolute;
  inset: -0.9em -1.2em;
  z-index: -2;
  background: radial-gradient(closest-side, rgba(200, 235, 255, 0.95), rgba(70, 150, 255, 0.4) 45%, transparent);
  animation: hw-clarao @D(0.9s) @S linear both;
}
""", BATE_KF + """
@keyframes hw-raio {
  0% { opacity: 0; transform: scale(1.5); filter: brightness(4); }
  8% { opacity: 1; transform: translate(0.06em, -0.03em) scale(1.08); }
  16% { transform: translate(-0.06em, 0.03em); filter: brightness(1); }
  24% { transform: translate(0.04em, 0.02em); filter: brightness(2.4); }
  34% { transform: translate(-0.03em, -0.02em); filter: brightness(1); }
  46% { transform: translate(0.015em, 0); filter: brightness(1.7); }
  60%, to { opacity: 1; transform: none; filter: brightness(1); }
}
@keyframes hw-descarga {
  0% { opacity: 0; clip-path: inset(0 0 100% 0); }
  8% { opacity: 1; clip-path: inset(0); }
  16% { opacity: 0.2; transform: none; }
  17% { opacity: 1; transform: scaleX(-1); }
  28% { opacity: 0.1; transform: scaleX(-1); }
  34% { opacity: 1; transform: none; }
  50% { opacity: 0.7; clip-path: inset(0); }
  to { opacity: 0; clip-path: inset(0); }
}
@keyframes hw-clarao {
  0% { opacity: 0; transform: scale(0.4); }
  8% { opacity: 1; transform: scale(1.25); }
  20% { opacity: 0.25; }
  26% { opacity: 0.9; }
  to { opacity: 0.28; transform: none; }
}
""")

mov("galaxia", """
.segment {
  transform-origin: 50% 100%;
  @TOCA segment hw-galaxia calc(var(--segment-duration) + 0.1s) var(--on-segment-starts) linear [hw-estrelas];
}
.segment::before {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  width: 0.035em;
  height: 0.035em;
  border-radius: 50%;
  color: #FFFFFF;
  background: currentColor;
  box-shadow: -2.6em -0.9em, -1.7em 0.8em 0 0.01em, -0.9em -1.3em, 0.4em 1.1em, 1.2em -1em 0 0.012em, 2.1em 0.6em,
    2.8em -0.4em, -3.1em 0.3em, 0.1em -1.6em 0 0.008em, 1.7em 1.4em, -2.2em 1.5em, 3.2em 1.1em;
  animation: hw-estrelas 0.8s var(--on-segment-starts) ease-in-out infinite alternate;
}
""", """
@keyframes hw-galaxia {
  from { opacity: 0; transform: perspective(7em) rotateX(46deg) translateY(1.7em) scale(1.35); }
  12% { opacity: 1; }
  to { opacity: 1; transform: perspective(7em) rotateX(46deg) translateY(-0.7em) scale(1.02); }
}
@keyframes hw-estrelas {
  from { opacity: 0.35; }
  to { opacity: 1; }
}
""")

mov("laser", """
.word {
  @TOCA word hw-liga 0.25s @S linear;
}
@TAG {
  text-shadow: none;
  padding-top: 0.16em;
  @TOCA word hw-parado 0.1s @S linear [hw-corta, hw-feixe, hw-trilho];
}
@LETRA {
  display: inline-block;
  animation: hw-corta @D(0.7s) calc(@S + @D(0.5s) * var(--letter-index) / var(--letter-count)) ease-out both;
}
@ANTES {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: 0.06em;
  height: 0.055em;
  border-radius: 1em;
  background: #FFFFFF;
  box-shadow: 0 0 0.08em 0.02em #FF2338, 0 0 0.35em 0.05em rgba(255, 20, 50, 0.9);
  transform-origin: 0 50%;
  animation: hw-trilho @D(0.5s) @S linear both;
}
@DEPOIS {
  content: '';
  position: absolute;
  top: -0.9em;
  bottom: -0.35em;
  left: 0;
  width: 0.07em;
  border-radius: 1em;
  background: #FFFFFF;
  box-shadow: 0 0 0.1em 0.03em #FF2338, 0 0 0.5em 0.1em rgba(255, 20, 50, 0.9), 0 0 1.2em 0.15em rgba(255, 20, 50, 0.55);
  animation: hw-feixe @D(0.62s) @S linear both;
}
""", """
@keyframes hw-liga {
  from { opacity: 0; filter: brightness(3); }
  to { opacity: 1; filter: none; }
}
@keyframes hw-parado {
  from { opacity: 1; }
  to { opacity: 1; }
}
@keyframes hw-corta {
  0% { opacity: 0; color: #FFFFFF; transform: translateY(-0.12em); }
  5% { opacity: 1; color: #FFFFFF; text-shadow: 0 0 0.2em #FFFFFF, 0 0 0.6em #FF2338; }
  40% { color: #FFC0B0; text-shadow: 0 0 0.15em #FF5A3A, 0 0 0.5em #FF2338; }
  to { opacity: 1; transform: none; text-shadow: 0 0 0.05em #FF2338, 0 0 0.3em rgba(255, 30, 60, 0.75); }
}
@keyframes hw-feixe {
  0% { left: 0; opacity: 0; }
  5% { opacity: 1; }
  82% { left: 100%; opacity: 1; }
  to { left: 100%; opacity: 0; transform: scaleY(0); }
}
@keyframes hw-trilho {
  from { transform: scaleX(0); }
  to { transform: none; }
}
""", letras=True)

_BUM = "polygon(50% 0, 58% 22%, 76% 6%, 74% 27%, 97% 20%, 84% 40%, 100% 52%, 83% 60%, 94% 82%, 72% 74%, 68% 98%, 54% 79%, 38% 100%, 34% 77%, 12% 90%, 19% 67%, 0 58%, 16% 45%, 3% 24%, 25% 29%, 26% 7%, 42% 23%)"
mov("quadrinhos", PULA + f"""
@TAG {{
  isolation: isolate;
  text-shadow: 0.05em 0.06em 0 #111111;
  -webkit-text-stroke: 0.09em #111111;
  paint-order: stroke fill;
  padding: 0.62em 0.5em 0.42em;
  rotate: -5deg;
  @TOCA word hw-soco @D(0.5s) @S @MOLA [hw-estouro, hw-estouro2];
}}
@ANTES {{
  content: '';
  position: absolute;
  inset: 0.08em -0.3em -0.12em;
  z-index: -1;
  background: radial-gradient(circle, rgba(255, 120, 0, 0.55) 28%, transparent 32%) 0 0 / 0.17em 0.17em, #FFD90F;
  clip-path: {_BUM};
  animation: hw-estouro @D(0.45s) @S @MOLA both;
}}
@DEPOIS {{
  content: '';
  position: absolute;
  inset: -0.14em -0.62em -0.34em;
  z-index: -2;
  background: #E8112D;
  clip-path: {_BUM};
  animation: hw-estouro2 @D(0.6s) @S @MOLA both;
}}
""", PULA_KF + """
@keyframes hw-soco {
  from { opacity: 0; transform: scale(0.2) rotate(14deg); }
  20% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes hw-estouro {
  from { transform: scale(0.1) rotate(-50deg); }
  to { transform: none; }
}
@keyframes hw-estouro2 {
  from { transform: scale(0.1) rotate(60deg); }
  to { transform: rotate(9deg); }
}
""")

mov("terror", PISCA + """
@TAG {
  isolation: isolate;
  text-shadow: 0 0 0.12em #000000, 0 0 0.5em rgba(190, 0, 0, 0.9);
  @TOCA word hw-susto @D(0.7s) @S linear [hw-escorre, hw-vulto, hw-treme];
}
@LETRA {
  display: inline-block;
  animation: hw-treme 0.36s calc(@S + var(--letter-index) * -0.07s) steps(2, end) infinite;
}
@ANTES {
  content: '';
  position: absolute;
  inset: -0.5em -0.8em;
  z-index: -1;
  background: radial-gradient(closest-side, rgba(0, 0, 0, 0.75), transparent);
  animation: hw-vulto @D(0.9s) calc(@S - 0.1s) ease-out both;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: 0.06em;
  right: 0.06em;
  top: 0.72em;
  height: 0.85em;
  z-index: -1;
  background: url('asset:icone-sangue') 0 0 / 1.7em 100% repeat-x;
  transform-origin: 50% 0;
  animation: hw-escorre @D(1.6s) calc(@S + 0.15s) cubic-bezier(0.3, 0.1, 0.5, 1) both;
}
""", PISCA_KF + """
@keyframes hw-susto {
  0% { opacity: 0; transform: scale(2.6); }
  10% { opacity: 1; transform: scale(1.05); }
  18% { opacity: 0; }
  26% { opacity: 1; transform: translateX(-0.12em) skewX(12deg); }
  34% { opacity: 0.2; }
  42% { opacity: 1; transform: translateX(0.08em) skewX(-8deg); }
  52%, to { opacity: 1; transform: none; }
}
@keyframes hw-treme {
  0% { translate: 0 0; rotate: -1.5deg; }
  50% { translate: 0.015em -0.02em; rotate: 1.5deg; }
  to { translate: -0.01em 0.01em; rotate: 0deg; }
}
@keyframes hw-escorre {
  from { clip-path: inset(0 0 100% 0); transform: scaleY(0.3); }
  to { clip-path: inset(0); transform: none; }
}
@keyframes hw-vulto {
  from { opacity: 0; transform: scale(1.8); }
  to { opacity: 1; transform: none; }
}
""", letras=True)

mov("projetor", """
.segment {
  @TOCA segment hw-pelicula 0.5s var(--on-segment-starts) steps(1, end);
}
.word {
  @TOCA word hw-quadro 0.3s @S steps(3, end);
}
@TAG {
  isolation: isolate;
  padding-block: 0.68em 0.55em;
  @TOCA word hw-quadro @D(0.45s) @S steps(4, end) [hw-contagem, hw-roda];
}
@ANTES {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  width: 2.3em;
  height: 2.3em;
  margin: -1.15em;
  z-index: -1;
  border-radius: 50%;
  background:
    radial-gradient(closest-side, transparent 72%, #F6E7C1 73%, #F6E7C1 76%, transparent 77%, transparent 91%, #F6E7C1 92%, #F6E7C1 97%, transparent 98%),
    linear-gradient(#F6E7C1, #F6E7C1) 50% 50% / 100% 0.03em no-repeat,
    linear-gradient(#F6E7C1, #F6E7C1) 50% 50% / 0.03em 100% no-repeat,
    radial-gradient(closest-side, rgba(28, 20, 12, 0.82) 96%, transparent 97%);
  animation: hw-roda @D(0.3s) calc(@S - 0.1s) steps(3, end) both;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  width: 2.2em;
  height: 2.2em;
  margin: -1.1em;
  z-index: -1;
  border-radius: 50%;
  background: conic-gradient(rgba(246, 231, 193, 0.5) 0 80deg, rgba(246, 231, 193, 0) 170deg);
  animation: hw-contagem 1s calc(@S - 0.1s) linear infinite;
}
""", """
@keyframes hw-pelicula {
  0% { translate: 0 0.12em; }
  14% { translate: 0.03em -0.06em; }
  28% { translate: -0.03em 0.04em; }
  42% { translate: 0.02em 0; }
  56% { translate: 0 -0.03em; }
  80%, to { translate: 0 0; }
}
@keyframes hw-quadro {
  from { opacity: 0; transform: translateY(0.5em); }
  to { opacity: 1; transform: none; }
}
@keyframes hw-contagem {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
@keyframes hw-roda {
  from { opacity: 0; transform: scale(1.3); }
  to { opacity: 1; transform: none; }
}
""")

mov("letreiro", PULA + """
@TAG {
  isolation: isolate;
  text-shadow: 0 0 0.12em rgba(255, 225, 130, 0.9), 0 0.04em 0.03em rgba(70, 0, 0, 0.9);
  padding: 0.3em 0.5em;
  margin-block: 0.18em;
  transform-origin: 50% 0;
  @TOCA word hw-placa @D(1s) @S linear [hw-lampadas, hw-lampadas2];
}
@ANTES {
  content: '';
  position: absolute;
  inset: 0;
  z-index: -1;
  border-radius: 0.2em;
  background: linear-gradient(#C41230, #7A0418);
  box-shadow: 0 0 0 0.05em #F6C453, 0 0.12em 0.35em rgba(0, 0, 0, 0.6), 0 0 0.9em rgba(255, 170, 60, 0.45);
}
@DEPOIS {
  content: '';
  position: absolute;
  inset: 0.05em;
  z-index: -1;
  background:
    radial-gradient(circle, #FFFBE6 22%, #FFC93C 34%, transparent 42%) 0 0 / 0.26em 0.2em repeat-x,
    radial-gradient(circle, #FFFBE6 22%, #FFC93C 34%, transparent 42%) 0 100% / 0.26em 0.2em repeat-x,
    radial-gradient(circle, #FFFBE6 22%, #FFC93C 34%, transparent 42%) 0 0 / 0.2em 0.26em repeat-y,
    radial-gradient(circle, #FFFBE6 22%, #FFC93C 34%, transparent 42%) 100% 0 / 0.2em 0.26em repeat-y;
  filter: drop-shadow(0 0 0.06em #FFC93C);
  animation: hw-lampadas 0.5s @S steps(4, end) infinite, hw-lampadas2 0.25s @S steps(2, end) infinite;
}
""", PULA_KF + """
@keyframes hw-placa {
  0% { opacity: 0; transform: perspective(5em) rotateX(-95deg); animation-timing-function: ease-in; }
  5% { opacity: 1; }
  28% { transform: perspective(5em) rotateX(38deg); animation-timing-function: ease-in-out; }
  50% { transform: perspective(5em) rotateX(-24deg); animation-timing-function: ease-in-out; }
  72% { transform: perspective(5em) rotateX(11deg); animation-timing-function: ease-in-out; }
  to { opacity: 1; transform: perspective(5em) rotateX(0deg); }
}
@keyframes hw-lampadas {
  from { background-position: 0 0, 0 100%, 0 0, 100% 0; }
  to { background-position: 0.52em 0, -0.52em 100%, 0 -0.52em, 100% 0.52em; }
}
@keyframes hw-lampadas2 {
  from { opacity: 1; }
  to { opacity: 0.6; }
}
""")

mov("holograma", PISCA + """
@TAG {
  isolation: isolate;
  padding-top: 0.18em;
  text-shadow: 0 0 0.08em #BFF8FF, 0 0 0.35em #19D3FF;
  @TOCA word hw-projeta @D(0.8s) @S linear [hw-cone, hw-linhas, hw-anel];
}
@LETRA {
  display: inline-block;
  padding-top: 0.32em;  /* o fundo recortado pela letra precisa cobrir o acento (Í, Ã, Ó) */
  margin-top: -0.32em;
  -webkit-mask: repeating-linear-gradient(0deg, #000 0 0.055em, rgba(0, 0, 0, 0.3) 0.055em 0.085em) 0 0 / 100% 0.85em;
  mask: repeating-linear-gradient(0deg, #000 0 0.055em, rgba(0, 0, 0, 0.3) 0.055em 0.085em) 0 0 / 100% 0.85em;
  animation: hw-linhas 2.4s @S linear infinite;
}
@ANTES {
  content: '';
  position: absolute;
  left: -0.15em;
  right: -0.15em;
  top: 0.28em;
  height: 1.95em;
  z-index: -1;
  background: linear-gradient(0deg, rgba(110, 235, 255, 0.75), rgba(40, 200, 255, 0.16) 60%, transparent);
  clip-path: polygon(0 0, 100% 0, 58% 100%, 42% 100%);
  transform-origin: 50% 100%;
  animation: hw-cone @D(0.5s) calc(@S - 0.1s) @EASE both;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: 50%;
  top: 2.12em;
  width: 0.95em;
  height: 0.2em;
  margin-left: -0.475em;
  border-radius: 50%;
  border: 0.035em solid #8DF3FF;
  background: radial-gradient(closest-side, #FFFFFF, rgba(60, 215, 255, 0.5));
  box-shadow: 0 0 0.3em #19D3FF, 0 0 0 0.09em rgba(60, 215, 255, 0.28);
  animation: hw-anel 0.7s calc(@S - 0.1s) ease-in-out infinite alternate;
}
""", PISCA_KF + """
@keyframes hw-projeta {
  0% { opacity: 0; transform: translateY(1.2em) scale(0.1, 0.4); }
  22% { opacity: 0.9; transform: translateY(0) scale(1.05, 1.1); }
  28% { opacity: 0.3; transform: translateX(0.12em) skewX(18deg); }
  34% { opacity: 1; transform: none; }
  52% { opacity: 1; transform: none; }
  55% { opacity: 0.4; transform: translateX(-0.08em) skewX(-14deg); }
  60%, to { opacity: 1; transform: none; }
}
@keyframes hw-linhas {
  from { -webkit-mask-position: 0 0; mask-position: 0 0; }
  to { -webkit-mask-position: 0 0.85em; mask-position: 0 0.85em; }
}
@keyframes hw-cone {
  from { opacity: 0; transform: scaleY(0); }
  to { opacity: 1; transform: none; }
}
@keyframes hw-anel {
  from { opacity: 0.75; transform: scale(0.92); }
  to { opacity: 1; transform: scale(1.08); }
}
""", letras=True)

mov("colosso", BATE + """
@TAG {
  text-shadow: none;
  padding: 0.16em 0.1em 0;
  filter: drop-shadow(0.01em 0.012em 0 #A86A12) drop-shadow(0.014em 0.022em 0 #8A5009)
    drop-shadow(0.024em 0.04em 0 #5E3305) drop-shadow(0 0.1em 0.14em rgba(0, 0, 0, 0.7));
  @TOCA word hw-colosso @D(0.95s) calc(@S - 0.08s) cubic-bezier(0.15, 0.85, 0.25, 1) [hw-metal, hw-cruz];
}
@LETRA {
  display: inline-block;
  padding-top: 0.32em;  /* o fundo recortado pela letra precisa cobrir o acento (Í, Ã, Ó) */
  margin-top: -0.32em;
  color: transparent;
  background: linear-gradient(100deg, transparent 42%, rgba(255, 255, 255, 0.95) 50%, transparent 58%) 160% 0 / 260% 100% no-repeat,
    linear-gradient(180deg, #FFF8D6 12%, #FFD766 36%, #C98A1B 50%, #FFE792 56%, #E0A02A 84%);
  -webkit-background-clip: text;
  background-clip: text;
  animation: hw-metal @D(0.9s) calc(@S + 0.35s + var(--letter-index) * 0.05s) ease-in-out both;
}
@DEPOIS {
  content: '';
  position: absolute;
  right: -0.4em;
  top: -0.42em;
  width: 1.2em;
  height: 1.2em;
  background: radial-gradient(closest-side, #FFFFFF 5%, rgba(255, 235, 170, 0.6) 14%, transparent 30%),
    linear-gradient(90deg, transparent, #FFFFFF, transparent) 50% 50% / 100% 0.035em no-repeat,
    linear-gradient(0deg, transparent, #FFFFFF, transparent) 50% 50% / 0.035em 100% no-repeat;
  animation: hw-cruz @D(0.9s) calc(@S + 0.55s) ease-in-out both;
}
""", BATE_KF + """
@keyframes hw-colosso {
  from { opacity: 0; transform: perspective(6em) translateZ(4.6em) rotateY(55deg) rotateX(-20deg); }
  25% { opacity: 1; }
  70% { transform: perspective(6em) translateZ(-0.5em) rotateY(-9deg); }
  to { opacity: 1; transform: perspective(6em) translateZ(0) rotateY(0deg); }
}
@keyframes hw-metal {
  from { background-position: 160% 0, 0 0; }
  to { background-position: -60% 0, 0 0; }
}
@keyframes hw-cruz {
  from { opacity: 0; transform: scale(0) rotate(-45deg); }
  45% { opacity: 1; transform: scale(1.15) rotate(0deg); }
  to { opacity: 0.85; transform: scale(0.6) rotate(20deg); }
}
""", letras=True)

# ================================================================== COM ÍCONE
mov("bomba", BATE + """
@TAG {
  isolation: isolate;
  -webkit-text-stroke: 0.07em #1A0D08;
  paint-order: stroke fill;
  text-shadow: 0 0.05em 0 #1A0D08;
  padding: 0.55em 0.35em 0.4em;
  @TOCA word hw-explode @D(1s) calc(@S - 0.22s) linear [hw-pavio, hw-bum];
}
@ANTES {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  width: 1.3em;
  height: 1.3em;
  margin: -0.65em;
  background: url('asset:icone-bomba') center / contain no-repeat;
  animation: hw-pavio @D(1s) calc(@S - 0.22s) linear both;
}
@DEPOIS {
  content: '';
  position: absolute;
  top: 50%;
  left: -0.75em;
  right: -0.75em;
  height: 2.7em;
  margin-top: -1.3em;
  z-index: -1;
  background: url('asset:icone-explosao') center / 100% 100% no-repeat;
  animation: hw-bum @D(1s) calc(@S - 0.22s) linear both;
}
""", BATE_KF + """
@keyframes hw-explode {
  0%, 27% { -webkit-text-fill-color: transparent; -webkit-text-stroke-color: transparent; text-shadow: none; transform: none; }
  28% { -webkit-text-fill-color: currentColor; -webkit-text-stroke-color: #1A0D08; transform: scale(0.3); }
  40% { transform: scale(1.35) rotate(-4deg); }
  48% { transform: scale(1) translate(-0.08em, 0.04em); }
  55% { transform: scale(1.06) translate(0.07em, -0.04em); }
  62% { transform: translate(-0.05em, -0.02em); }
  72% { transform: translate(0.03em, 0.02em); }
  82%, to { -webkit-text-fill-color: currentColor; -webkit-text-stroke-color: #1A0D08; transform: none; }
}
@keyframes hw-pavio {
  0% { opacity: 0; transform: translateY(-1.8em) rotate(-40deg); }
  10% { opacity: 1; transform: translateY(0) rotate(0deg); }
  15% { transform: scale(1.1) rotate(-10deg); }
  20% { transform: scale(0.95) rotate(10deg); }
  27% { opacity: 1; transform: scale(1.4) rotate(-6deg); }
  29%, to { opacity: 0; transform: scale(2); }
}
@keyframes hw-bum {
  0%, 26% { opacity: 0; transform: scale(0.1) rotate(-30deg); }
  36% { opacity: 1; transform: scale(1.3) rotate(6deg); }
  50% { transform: scale(0.95) rotate(0deg); }
  60% { transform: scale(1.04); }
  to { opacity: 1; transform: none; }
}
""")

mov("foguete", PULA + """
@TAG {
  isolation: isolate;
  padding: 0.26em 0.85em 0 0;
  @TOCA word hw-decola @D(0.8s) @S @EASE [hw-voo, hw-rastro];
}
@ANTES {
  content: '';
  position: absolute;
  right: -0.15em;
  top: -0.1em;
  width: 1.15em;
  height: 1.15em;
  z-index: 1;
  background: url('asset:icone-foguete') center / contain no-repeat;
  filter: drop-shadow(-0.05em 0.08em 0.1em rgba(255, 120, 30, 0.8));
  animation: hw-voo @D(0.95s) @S cubic-bezier(0.25, 0.7, 0.3, 1) both;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: -0.5em;
  right: 0.5em;
  bottom: 0.05em;
  height: 0.3em;
  z-index: -1;
  border-radius: 1em;
  background: linear-gradient(90deg, transparent, #FF5A1F 45%, #FFC83D 80%, #FFFFFF);
  filter: blur(0.05em);
  rotate: -7deg;
  transform-origin: 100% 50%;
  animation: hw-rastro @D(1.1s) @S ease-out both;
}
""", PULA_KF + """
@keyframes hw-decola {
  from { opacity: 0; transform: translate(-0.9em, 0.7em) skewX(-24deg); }
  35% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes hw-voo {
  0% { opacity: 0; transform: translate(-4em, 2.2em) scale(0.6) rotate(14deg); }
  12% { opacity: 1; }
  60% { transform: translate(0.35em, -0.3em) scale(1.25) rotate(-4deg); }
  78% { transform: translate(-0.05em, 0.05em) scale(0.97); }
  90% { transform: translate(0.03em, -0.05em); }
  to { opacity: 1; transform: none; }
}
@keyframes hw-rastro {
  0% { opacity: 0; transform: scaleX(0); transform-origin: 0 50%; }
  12% { opacity: 1; }
  45% { opacity: 1; transform: scaleX(1); transform-origin: 0 50%; }
  to { opacity: 0.55; transform: scaleX(0.75) scaleY(0.4); transform-origin: 100% 50%; }
}
""")

mov("paixao", PULA + AO_LADO + """
@TAG {
  @TOCA word hw-apaixona @D(0.6s) @S @MOLA [hw-coracao, hw-sobem];
}
@ANTES {
  background-image: url('asset:icone-coracao');
  animation: hw-coracao 0.85s @S linear infinite;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: 0.2em;
  right: -0.4em;
  bottom: 0.7em;
  height: 1.7em;
  background:
    url('asset:icone-coracao') 6% 100% / 0.5em no-repeat, url('asset:icone-coracao') 34% 62% / 0.32em no-repeat,
    url('asset:icone-coracao') 58% 88% / 0.44em no-repeat, url('asset:icone-coracao') 80% 48% / 0.3em no-repeat,
    url('asset:icone-coracao') 97% 78% / 0.52em no-repeat;
  animation: hw-sobem 1.3s @S ease-out infinite;
}
""", PULA_KF + """
@keyframes hw-apaixona {
  from { opacity: 0; transform: scale(0.3); }
  30% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes hw-coracao {
  0% { transform: scale(0.8); animation-timing-function: ease-out; }
  14% { transform: scale(1.32) rotate(-6deg); animation-timing-function: ease-in; }
  28% { transform: scale(0.95); animation-timing-function: ease-out; }
  42% { transform: scale(1.2) rotate(4deg); animation-timing-function: ease-in; }
  60%, to { transform: scale(0.92); }
}
@keyframes hw-sobem {
  0% { opacity: 0; transform: translateY(0.7em) scale(0.7); }
  25% { opacity: 1; }
  60% { opacity: 1; }
  to { opacity: 0; transform: translateY(-0.55em) scale(1.08); }
}
""")

mov("grana", BATE + AO_LADO + """
@TAG {
  text-shadow: 0 0.045em 0 #0B5B2A, 0 0.1em 0.14em rgba(0, 0, 0, 0.6);
  @TOCA word hw-lucro @D(0.65s) @S @MOLA [hw-saco, hw-chuva];
}
@ANTES {
  background-image: url('asset:icone-saco');
  animation: hw-saco @D(0.8s) @S @MOLA both;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: -0.3em;
  right: -0.5em;
  top: -1.5em;
  height: 3em;
  z-index: 1;
  background:
    url('asset:icone-nota') 4% 8% / 0.74em no-repeat, url('asset:icone-moeda') 27% 34% / 0.42em no-repeat,
    url('asset:icone-nota') 49% 0 / 0.66em no-repeat, url('asset:icone-moeda') 66% 24% / 0.46em no-repeat,
    url('asset:icone-nota') 88% 12% / 0.76em no-repeat, url('asset:icone-moeda') 99% 46% / 0.38em no-repeat;
  animation: hw-chuva 1.25s @S linear infinite;
}
""", BATE_KF + """
@keyframes hw-lucro {
  from { opacity: 0; transform: translateY(-0.8em) scaleY(1.5); }
  30% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes hw-saco {
  from { transform: translateY(-1.6em) scale(1.2, 0.8); }
  55% { transform: scale(1.3, 0.75); }
  to { transform: none; }
}
@keyframes hw-chuva {
  0% { opacity: 0; transform: translateY(-0.9em) rotate(-3deg); }
  18% { opacity: 1; }
  50% { transform: translateY(0) rotate(3deg); }
  72% { opacity: 1; }
  to { opacity: 0; transform: translateY(1.1em) rotate(-3deg); }
}
""")

mov("sirene", BATE + AO_LADO + """
@TAG {
  isolation: isolate;
  @TOCA word hw-alarme @D(0.6s) @S linear [hw-giroflex, hw-luzes];
}
@ANTES {
  background-image: url('asset:icone-sirene');
  transform-origin: 50% 100%;
  animation: hw-giroflex 0.4s @S ease-in-out infinite alternate;
}
@DEPOIS {
  content: '';
  position: absolute;
  inset: -0.75em -1em;
  z-index: -1;
  background: radial-gradient(closest-side, rgba(255, 20, 40, 0.95), transparent) 0 50% / 62% 100% no-repeat,
    radial-gradient(closest-side, rgba(30, 90, 255, 0.95), transparent) 100% 50% / 62% 100% no-repeat;
  animation: hw-luzes 0.5s @S steps(1, end) infinite;
}
""", BATE_KF + """
@keyframes hw-alarme {
  0% { opacity: 0; transform: scale(1.8); }
  18% { opacity: 1; transform: none; }
  30% { transform: translateX(-0.08em); }
  42% { transform: translateX(0.08em); }
  54% { transform: translateX(-0.05em); }
  66% { transform: translateX(0.05em); }
  80%, to { opacity: 1; transform: none; }
}
@keyframes hw-giroflex {
  from { transform: rotate(-9deg) scale(1); }
  to { transform: rotate(9deg) scale(1.14); }
}
@keyframes hw-luzes {
  0% { background-size: 92% 100%, 0% 0%; }
  50% { background-size: 0% 0%, 92% 100%; }
  to { background-size: 92% 100%, 0% 0%; }
}
""")

mov("coroa", PULA + """
@TAG {
  padding-top: 0.74em;
  transform-origin: 50% 100%;
  @TOCA word hw-reverencia @D(1s) @S linear [hw-coroa, hw-joias];
}
@ANTES {
  content: '';
  position: absolute;
  left: 50%;
  top: -0.08em;
  width: 1.1em;
  height: 1.1em;
  margin-left: -0.55em;
  background: url('asset:icone-coroa') center / contain no-repeat;
  filter: drop-shadow(0 0 0.14em rgba(255, 200, 60, 0.9)) drop-shadow(0 0.05em 0.05em rgba(0, 0, 0, 0.5));
  animation: hw-coroa @D(1s) @S linear both;
}
@DEPOIS {
  content: '';
  position: absolute;
  inset: -0.55em -0.5em -0.1em;
  background: url('asset:icone-brilho') 0 20% / 0.42em no-repeat, url('asset:icone-brilho') 100% 6% / 0.5em no-repeat,
    url('asset:icone-brilho') 96% 92% / 0.32em no-repeat;
  animation: hw-joias 0.8s calc(@S + 0.32s) ease-in-out infinite alternate both;
}
""", PULA_KF + """
@keyframes hw-reverencia {
  0% { opacity: 0; transform: translateY(0.4em); }
  14% { opacity: 1; transform: none; }
  34% { transform: none; }
  40% { transform: scale(1.1, 0.74); }
  54% { transform: scale(0.96, 1.08); }
  68%, to { opacity: 1; transform: none; }
}
@keyframes hw-coroa {
  0% { opacity: 0; transform: translateY(-2.6em) rotate(-50deg); animation-timing-function: cubic-bezier(0.6, 0, 0.9, 0.6); }
  10% { opacity: 1; }
  36% { transform: translateY(0.14em) rotate(0deg); animation-timing-function: ease-out; }
  52% { transform: translateY(-0.42em) rotate(12deg); animation-timing-function: ease-in; }
  68% { transform: none; }
  80% { transform: translateY(-0.08em) rotate(-4deg); }
  to { opacity: 1; transform: none; }
}
@keyframes hw-joias {
  from { opacity: 0; transform: scale(0.85); }
  to { opacity: 1; transform: none; }
}
""")

mov("claquete", BATE + """
@TAG {
  isolation: isolate;
  text-shadow: none;
  padding: 0.62em 0.4em 0.16em;
  margin-block: 0.12em;
  @TOCA word hw-gravando @D(0.9s) calc(@S - 0.12s) linear [hw-bate-claquete];
}
@ANTES {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  top: 0.02em;
  height: 0.34em;
  border-radius: 0.05em;
  background: repeating-linear-gradient(115deg, #FFFFFF 0 0.24em, #15161A 0.24em 0.48em);
  box-shadow: 0 0 0 0.03em #15161A;
  transform-origin: 0 100%;
  animation: hw-bate-claquete @D(0.9s) calc(@S - 0.12s) linear both;
}
@DEPOIS {
  content: '';
  position: absolute;
  inset: 0.38em 0 0;
  z-index: -1;
  border-radius: 0.05em 0.05em 0.1em 0.1em;
  background: linear-gradient(rgba(255, 255, 255, 0.75), rgba(255, 255, 255, 0.75)) 0 0.13em / 100% 0.025em no-repeat, #15161A;
  box-shadow: 0 0 0 0.03em #15161A, 0 0.12em 0.3em rgba(0, 0, 0, 0.55);
}
""", BATE_KF + """
@keyframes hw-gravando {
  0% { opacity: 0; transform: translateY(0.9em) rotate(5deg); }
  16% { opacity: 1; transform: none; }
  36% { transform: none; }
  40% { transform: translateY(0.09em) scale(1.06, 0.95); }
  50% { transform: translateY(-0.03em) rotate(-1.5deg); }
  60%, to { opacity: 1; transform: none; }
}
@keyframes hw-bate-claquete {
  0% { transform: rotate(-4deg); }
  22% { transform: rotate(-27deg); animation-timing-function: cubic-bezier(0.7, 0, 1, 0.6); }
  38% { transform: rotate(0deg); }
  48% { transform: rotate(-7deg); }
  58%, to { transform: none; }
}
""")

mov("abducao", PULA + """
@TAG {
  isolation: isolate;
  padding-top: 1.12em;
  text-shadow: 0 0 0.1em #0A3D12, 0 0 0.35em rgba(120, 255, 90, 0.95);
  @TOCA word hw-chega @D(0.3s) calc(@S - 0.15s) linear [hw-nave, hw-puxa, hw-boia];
}
@LETRA {
  display: inline-block;
  animation: hw-puxa @D(0.7s) calc(@S + var(--letter-index) * 0.045s) cubic-bezier(0.2, 0.8, 0.3, 1.2) both,
    hw-boia 0.9s calc(@S + var(--letter-index) * -0.17s) ease-in-out infinite alternate;
}
@ANTES {
  content: '';
  position: absolute;
  left: 50%;
  top: -0.32em;
  width: 1.55em;
  height: 1.55em;
  margin-left: -0.775em;
  z-index: 1;
  background: url('asset:icone-nave') center / contain no-repeat;
  filter: drop-shadow(0 0.06em 0.2em rgba(140, 255, 90, 0.9));
  animation: hw-nave @D(1.1s) calc(@S - 0.15s) cubic-bezier(0.2, 0.8, 0.3, 1) both;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: -0.35em;
  right: -0.35em;
  top: 0.75em;
  bottom: -0.35em;
  z-index: -1;
  background: linear-gradient(180deg, rgba(215, 255, 150, 0.85), rgba(110, 255, 80, 0.32) 70%, rgba(110, 255, 80, 0));
  clip-path: polygon(42% 0, 58% 0, 100% 100%, 0 100%);
  transform-origin: 50% 0;
  animation: hw-chega @D(0.45s) calc(@S + 0.02s) ease-out both;
}
""", PULA_KF + """
@keyframes hw-chega {
  from { opacity: 0; }
  to { opacity: 1; }
}
@keyframes hw-nave {
  0% { transform: translate(4.5em, -2em) rotate(28deg) scale(0.5); }
  35% { transform: translate(-0.5em, 0.1em) rotate(-14deg) scale(1.08); }
  60% { transform: translate(0.22em, -0.05em) rotate(7deg); }
  82% { transform: translate(-0.08em, 0.02em) rotate(-3deg); }
  to { transform: none; }
}
@keyframes hw-puxa {
  from { opacity: 0; transform: translateY(1.5em) rotate(40deg) scale(0.5); }
  35% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes hw-boia {
  from { translate: 0 0.05em; rotate: -3deg; }
  to { translate: 0 -0.07em; rotate: 3deg; }
}
""", letras=True)

_C = "linear-gradient(#FF3B3B, #FF3B3B)"
mov("alvo", BATE + AO_LADO + f"""
@TAG {{
  padding-inline: 1.3em 0.22em;
  margin-block: 0.14em;
  @TOCA word hw-acerta @D(0.8s) @S linear [hw-gira-alvo, hw-trava];
}}
@ANTES {{
  left: 0.2em;
  background-image: url('asset:icone-alvo');
  animation: hw-gira-alvo @D(0.8s) @S @EASE both;
}}
@DEPOIS {{
  content: '';
  position: absolute;
  inset: -0.1em -0.05em;
  --t: 0.055em;
  --c: 0.3em;
  background:
    {_C} 0 0 / var(--c) var(--t), {_C} 0 0 / var(--t) var(--c), {_C} 100% 0 / var(--c) var(--t), {_C} 100% 0 / var(--t) var(--c),
    {_C} 0 100% / var(--c) var(--t), {_C} 0 100% / var(--t) var(--c), {_C} 100% 100% / var(--c) var(--t), {_C} 100% 100% / var(--t) var(--c);
  background-repeat: no-repeat;
  filter: drop-shadow(0 0 0.08em rgba(255, 40, 40, 0.9));
  animation: hw-trava @D(0.8s) calc(@S - 0.05s) linear both;
}}
""", BATE_KF + """
@keyframes hw-acerta {
  0% { opacity: 0; }
  12% { opacity: 1; transform: none; }
  38% { transform: none; }
  43% { transform: scale(1.14) rotate(-2deg); }
  52% { transform: scale(0.97) rotate(1deg); }
  64%, to { opacity: 1; transform: none; }
}
@keyframes hw-gira-alvo {
  from { opacity: 0; transform: scale(3) rotate(-270deg); }
  25% { opacity: 1; }
  to { opacity: 1; transform: none; }
}
@keyframes hw-trava {
  0% { opacity: 0; transform: scale(1.7, 2.8) rotate(-12deg); animation-timing-function: cubic-bezier(0.2, 0.8, 0.3, 1); }
  15% { opacity: 1; }
  40% { transform: none; opacity: 1; }
  46% { opacity: 0.1; }
  52% { opacity: 1; }
  58% { opacity: 0.1; }
  64%, to { opacity: 1; transform: none; }
}
""")

mov("ideia", PULA + AO_LADO + """
@TAG {
  isolation: isolate;
  @TOCA word hw-acende @D(0.7s) @S linear [hw-lampada, hw-halo];
}
@ANTES {
  background-image: url('asset:icone-lampada');
  transform-origin: 50% 90%;
  animation: hw-lampada @D(0.8s) @S linear both;
}
@DEPOIS {
  content: '';
  position: absolute;
  left: -0.6em;
  top: 50%;
  width: 2.2em;
  height: 2.2em;
  margin-top: -1.15em;
  z-index: -1;
  background: radial-gradient(closest-side, rgba(255, 225, 90, 0.85) 20%, rgba(255, 210, 60, 0.25) 60%, transparent),
    repeating-conic-gradient(rgba(255, 226, 110, 0.75) 0 9deg, transparent 9deg 30deg);
  -webkit-mask: radial-gradient(closest-side, #000 40%, transparent);
  mask: radial-gradient(closest-side, #000 40%, transparent);
  animation: hw-halo @D(2.4s) @S linear both;
}
""", PULA_KF + """
@keyframes hw-acende {
  0% { opacity: 0; filter: brightness(0.35); transform: translateY(0.3em); }
  14% { opacity: 1; transform: none; }
  30% { filter: brightness(0.35); }
  34% { filter: brightness(1.2); }
  40% { filter: brightness(0.4); }
  48% { filter: brightness(1.5); }
  70%, to { opacity: 1; filter: brightness(1); transform: none; }
}
@keyframes hw-lampada {
  0% { transform: scale(0) rotate(-40deg); filter: grayscale(1) brightness(0.5); }
  22% { transform: scale(1.1) rotate(8deg); filter: grayscale(1) brightness(0.5); }
  30% { transform: none; filter: grayscale(1) brightness(0.5); }
  34% { filter: brightness(1.2); }
  40% { filter: grayscale(1) brightness(0.5); }
  48% { transform: scale(1.35) rotate(-8deg); filter: brightness(1.3); }
  64% { transform: scale(0.94) rotate(4deg); }
  to { transform: none; filter: brightness(1.05); }
}
@keyframes hw-halo {
  0%, 15% { opacity: 0; transform: scale(0.2) rotate(0deg); }
  22% { opacity: 1; transform: scale(1.25) rotate(14deg); }
  to { opacity: 0.9; transform: scale(1.05) rotate(80deg); }
}
""")


# ------------------------------------------------------------------ fichas
def f(id, nome, cat, saida, tom, quando, desc, base, tag, **k):
    CINE.append(dict(id=id, nome=nome, categoria=cat, mov=id, saida=saida, tom=tom, quando=quando, descricao=desc,
                     base=base, tag=tag, **k))


f("chamas", "Chamas", "viral", "desliga", ["impacto", "polêmica", "energia"],
  "A palavra-chave pega fogo: labaredas atrás, letras em brasa e fagulhas subindo. Polêmica, desafio, promoção quente, treino.",
  "Heavy Anton capitals; the punch word catches fire, with flames licking up behind glowing letters and embers rising. Blockbuster fire title.",
  dict(fonte="anton", peso=400, tam=4.8, esp=0.01, caixa="uppercase", cor="#FFFFFF"),
  dict(fonte="anton", peso=400, escala=1.45, cor="#FFB21E", caixa="uppercase", esp=0.02, respiro=0.16), cor_apoio="#FFB21E")
f("raio", "Raio", "viral", "desliga", ["impacto", "poder", "fé"],
  "Um raio cai do céu em cima da palavra-chave, com clarão e tremor elétrico. Poder, virada, fé, energia, super-herói.",
  "Black italic Archivo; a lightning bolt strikes the punch word from above with a flash and an electric shake. Thunder-god movie title.",
  dict(fonte="archivo", peso=900, italico=True, tam=4.4, esp=-0.02, caixa="uppercase", cor="#FFFFFF"),
  dict(fonte="archivo", peso=900, italico=True, escala=1.4, cor="#E9FBFF", caixa="uppercase", esp=-0.01), cor_apoio="#7FD6FF")
f("galaxia", "Galáxia", "classic", "evapora", ["épico", "ficção", "história"],
  "Abertura de saga espacial: a frase inteira deitada em perspectiva, indo embora para o fundo entre as estrelas. Contar história, era uma vez, humor nerd.",
  "Yellow League Gothic capitals laid back in deep perspective, crawling away into a starfield like a space-saga prologue.",
  dict(fonte="league-gothic", peso=400, tam=6.6, esp=0.03, caixa="uppercase", cor="#FFDF3A", alt=1.0, espaco=0.14),
  dict(fonte="league-gothic", peso=400, escala=1.25, cor="#FFFFFF", caixa="uppercase", esp=0.03), max_chars=26)
f("laser", "Laser", "modern", "corte", ["tech", "ficção", "ação"],
  "Um feixe de laser vermelho atravessa a tela e corta a palavra-chave letra por letra, que sai em brasa e esfria. Tech, ação, lançamento, segredo.",
  "Wide Orbitron; a red laser beam sweeps across and burns the punch word letter by letter, leaving a glowing cut line. Sci-fi action title.",
  dict(fonte="orbitron", peso=600, tam=3.6, esp=0.02, caixa="uppercase", cor="#F4F6FA"),
  dict(fonte="orbitron", peso=900, escala=1.45, cor="#FFD9DC", caixa="uppercase", esp=0.02), cor_apoio="#FF5264", max_chars=22)
f("quadrinhos", "Quadrinhos", "viral", "corte", ["humor", "herói", "infantil"],
  "A palavra-chave estoura num balão de impacto de gibi, amarelo e vermelho, com pontinhos de impressão. Humor, herói, infantil, reação exagerada.",
  "Bangers comic lettering; the punch word bursts out of a yellow and red comic impact star with halftone dots. Superhero comic look.",
  dict(fonte="bangers", peso=400, tam=5.2, esp=0.03, caixa="uppercase", cor="#FFFFFF", sep="contorno"),
  dict(fonte="bangers", peso=400, escala=1.45, cor="#FFFFFF", caixa="uppercase", esp=0.03, respiro=0.3), cor_apoio="#FFD90F")
f("terror", "Terror", "classic", "desliga", ["terror", "mistério", "alerta"],
  "Filme de terror: a palavra-chave dá um susto, treme e escorre sangue. Erros graves, medo, história real, Halloween.",
  "Creepster horror lettering that flickers on; the punch word jump-scares in, trembles and drips blood. Horror movie poster look.",
  dict(fonte="creepster", peso=400, tam=5.2, esp=0.03, cor="#F1EFE6"),
  dict(fonte="creepster", peso=400, escala=1.5, cor="#D90416", esp=0.03), cor_apoio="#E2413F")
f("projetor", "Projetor", "classic", "corte", ["nostalgia", "história", "humor"],
  "Cinema antigo: a contagem regressiva do rolo gira atrás da palavra-chave e a imagem treme como película. Nostalgia, bastidores, antes e depois.",
  "Art-deco Limelight in cream; a film-leader countdown disc sweeps round behind the punch word while the frame weaves like old celluloid.",
  dict(fonte="limelight", peso=400, tam=4.2, esp=0.01, cor="#F6E7C1"),
  dict(fonte="limelight", peso=400, escala=1.35, cor="#FFF9E8", esp=0.01, respiro=0.24), cor_apoio="#F6C453")
f("letreiro", "Letreiro", "classic", "recua", ["show", "estreia", "evento"],
  "Placa de cinema com lâmpadas correndo em volta: a palavra-chave cai balançando na placa vermelha. Estreia, evento, convite, anúncio.",
  "Limelight lettering; the punch word swings down on a red theatre marquee ringed with chasing light bulbs. Premiere night look.",
  dict(fonte="limelight", peso=400, tam=4.0, esp=0.01, cor="#FFFFFF"),
  dict(fonte="limelight", peso=400, escala=1.3, cor="#FFF1C2", caixa="uppercase", esp=0.03, respiro=0.18), cor_apoio="#F6C453")
f("holograma", "Holograma", "modern", "desliga", ["tech", "futuro", "IA"],
  "A palavra-chave é projetada como holograma azul, com cone de luz, linhas e falhas. IA, tecnologia, futuro, produto novo.",
  "Light spaced Outfit; the punch word is beamed up as a cyan hologram with scan lines, glitches and a projector cone beneath. Futuristic lab look.",
  dict(fonte="outfit", peso=400, tam=4.0, esp=0.06, cor="#E8FCFF"),
  dict(fonte="outfit", peso=700, escala=1.5, cor="#7DEBFF", caixa="uppercase", esp=0.05, respiro=0.22), cor_apoio="#7DEBFF")
f("colosso", "Colosso", "viral", "recua", ["épico", "luxo", "premiação"],
  "Logotipo de estúdio: a palavra-chave gira em 3D, em ouro maciço com volume, e a luz corre pelas letras. Prêmio, meta batida, abertura grandiosa.",
  "Bungee capitals; the punch word swings in as a solid extruded gold 3D title with a light sweep and a star flare. Film-studio logo look.",
  dict(fonte="montserrat", peso=800, tam=4.0, esp=-0.01, caixa="uppercase", cor="#FFFFFF"),
  dict(fonte="bungee", peso=400, escala=1.5, cor="#FFD766", caixa="uppercase", esp=0), cor_apoio="#FFD766")
f("bomba", "Bomba", "viral", "corte", ["impacto", "polêmica", "humor"],
  "Com ícone: cai uma bomba, o pavio treme e ela explode na palavra-chave. Notícia bombástica, revelação, promoção.",
  "Black Ops One stencil; a cartoon bomb drops in, shakes and explodes into the punch word. Bombshell-news look with a built-in icon.",
  dict(fonte="black-ops-one", peso=400, tam=4.2, esp=0, caixa="uppercase", cor="#FFFFFF"),
  dict(fonte="black-ops-one", peso=400, escala=1.45, cor="#FFFFFF", caixa="uppercase", esp=0, respiro=0.4), cor_apoio="#FFB02E")
f("foguete", "Foguete", "modern", "sobe", ["crescimento", "venda", "startup"],
  "Com ícone: um foguete cruza a tela com rastro de fogo e puxa a palavra-chave. Crescimento, lançamento, resultado, escala.",
  "Wide Unbounded; a rocket blasts across on a trail of fire and drags the punch word into place. Growth and launch look with a built-in icon.",
  dict(fonte="unbounded", peso=700, tam=3.5, esp=-0.03, cor="#FFFFFF"),
  dict(fonte="unbounded", peso=900, escala=1.35, cor="#FFC83D", esp=-0.03, respiro=0.2), cor_apoio="#FFC83D", max_chars=22)
f("paixao", "Paixão", "viral", "evapora", ["amor", "gratidão", "afeto"],
  "Com ícone: um coração bate ao lado da palavra-chave e corações sobem dela. Amor, gratidão, casal, família, mãe, declaração.",
  "Rounded Poppins with a Pacifico script punch word; a red heart beats beside it while little hearts float up. Love look with a built-in icon.",
  dict(fonte="poppins", peso=700, tam=4.2, esp=-0.02, cor="#FFFFFF"),
  dict(fonte="pacifico", peso=400, escala=1.45, cor="#FF7C93", esp=0, respiro=0.14), cor_apoio="#FF7C93")
f("grana", "Grana", "viral", "corte", ["dinheiro", "venda", "resultado"],
  "Com ícone: o saco de dinheiro cai ao lado e chovem notas e moedas na palavra-chave. Faturamento, desconto, comissão, renda.",
  "Montserrat black; a money bag thuds down beside the green punch word while notes and coins rain over it. Money look with built-in icons.",
  dict(fonte="montserrat", peso=900, tam=4.2, esp=-0.03, caixa="uppercase", cor="#FFFFFF"),
  dict(fonte="montserrat", peso=900, escala=1.4, cor="#5CF08A", caixa="uppercase", esp=-0.03, respiro=0.2), cor_apoio="#5CF08A")
f("sirene", "Sirene", "viral", "corte", ["alerta", "urgência", "notícia"],
  "Com ícone: a sirene gira e a luz vermelha e azul pisca atrás da palavra-chave. Alerta, urgente, golpe, cuidado, última hora.",
  "Tall Oswald capitals; a siren wobbles beside the punch word while red and blue police light flashes behind it. Emergency look with a built-in icon.",
  dict(fonte="oswald", peso=700, tam=4.8, esp=0.01, caixa="uppercase", cor="#FFFFFF"),
  dict(fonte="oswald", peso=700, escala=1.4, cor="#FFFFFF", caixa="uppercase", esp=0.02, respiro=0.22), cor_apoio="#FF5A66")
f("coroa", "Coroa", "magazine", "recua", ["realeza", "autoridade", "beleza"],
  "Com ícone: a coroa despenca, quica e encaixa em cima da palavra-chave, que se espreme e brilha. Autoridade, rainha, melhor do ano, premium.",
  "Gloock serif; a golden crown drops, bounces and settles on top of the punch word, which squashes and sparkles. Royal look with a built-in icon.",
  dict(fonte="gloock", peso=400, tam=4.6, esp=-0.01, cor="#FFFFFF"),
  dict(fonte="abril-fatface", peso=400, escala=1.4, cor="#FFD56B", esp=0, respiro=0.2), cor_apoio="#FFD56B")
f("claquete", "Claquete", "classic", "corte", ["bastidores", "cinema", "vlog"],
  "Com ícone: a palavra-chave vem escrita numa claquete de cinema que bate na hora da fala. Bastidores, gravação, parte 1, ação.",
  "Bebas Neue; the punch word is written on a film clapperboard that snaps shut as it is spoken. Behind-the-scenes look with a built-in icon.",
  dict(fonte="bebas-neue", peso=400, tam=5.6, esp=0.03, caixa="uppercase", cor="#FFFFFF"),
  dict(fonte="bebas-neue", peso=400, escala=1.3, cor="#FFFFFF", caixa="uppercase", esp=0.05, respiro=0.2), cor_apoio="#FFD23F")
f("abducao", "Abdução", "viral", "evapora", ["ficção", "humor", "mistério"],
  "Com ícone: um disco voador chega e puxa as letras da palavra-chave num facho verde. Curiosidade, loucura, segredo, coisa de outro mundo.",
  "Gabarito; a flying saucer swoops in and lifts the punch word letter by letter in a green tractor beam. Alien-movie look with a built-in icon.",
  dict(fonte="gabarito", peso=800, tam=4.6, esp=-0.01, cor="#FFFFFF"),
  dict(fonte="gabarito", peso=900, escala=1.4, cor="#E9FFD6", caixa="uppercase", esp=0.03, respiro=0.3), cor_apoio="#A8FF7A")
f("alvo", "Alvo", "modern", "recua", ["foco", "estratégia", "ação"],
  "Com ícone: a mira de filme de espião fecha e trava na palavra-chave, com o alvo ao lado. Meta, foco, público certo, estratégia.",
  "Space Grotesk; spy-movie targeting brackets close in and lock on the punch word beside a spinning bullseye. Goal look with a built-in icon.",
  dict(fonte="space-grotesk", peso=700, tam=4.2, esp=-0.02, cor="#FFFFFF"),
  dict(fonte="space-grotesk", peso=700, escala=1.35, cor="#FFFFFF", caixa="uppercase", esp=0, respiro=0.22), cor_apoio="#FF6B6B")
f("ideia", "Ideia", "modern", "sobe", ["dica", "ensino", "criativo"],
  "Com ícone: a lâmpada pisca, acende com raios de luz e ilumina a palavra-chave. Dica, ideia, sacada, explicação.",
  "Manrope with a Permanent Marker punch word; a light bulb flickers on with rays and lights the word up. Bright-idea look with a built-in icon.",
  dict(fonte="manrope", peso=800, tam=4.2, esp=-0.03, cor="#FFFFFF"),
  dict(fonte="permanent-marker", peso=400, escala=1.35, cor="#FFE45C", esp=0, respiro=0.2), cor_apoio="#FFE45C")
