---
name: legenda-inteligente
description: Versão alternativa de legenda feita com HyperFrames, com efeitos que o tscaps não tem (número contando, zoom punch na câmera, flash, emoji animado por palavra). Use só quando pedirem esses efeitos ou a versão HyperFrames; para legenda em geral use a skill legenda-premium.
---

# Legenda inteligente

Ferramentas em `/home/user/editor/legenda-ia/` (python: `/home/user/editor/.venv/bin/python -I`).
HyperFrames CLI: `node /home/user/editor/.agents/skills/hyperframes/scripts/plugin-cli.mjs`.

## Fluxo

1. **Transcrever** (palavra por palavra):
   `python -I transcrever.py VIDEO trabalho/palavras.json --idioma pt` (use `--modelo medium` se tiver música alta por baixo).
   Leia o texto impresso. Se vier lixo (♪, palavras sem sentido), refaça com modelo maior.
2. **Dirigir** — VOCÊ escreve `trabalho/plano.json` lendo a fala como um editor profissional (regras abaixo). Esta é a parte inteligente: nunca destaque palavras ao acaso.
3. **Construir**: `python -I construir.py VIDEO palavras.json plano.json trabalho/projeto`
4. **Checar**: no projeto, `check` (0 erros) e `snapshot --at t1,t2,…` nos momentos de destaque; olhe os PNGs.
5. **Renderizar**: `render --quality looks -o saida.mp4` (`draft` para testar rápido). Confira com ffprobe e extraia 3–6 quadros para ver.

## Formato do plano

```json
{
  "estilo": "viral | premium | caixa",
  "ajustes_estilo": {"papeis": {"destaque": "#FFE600"}},          // opcional: cores da marca
  "grupos": [ {"palavras": ["w0","w1","w2"], "layout": "linha|impacto", "posicao": "baixo|centro|cima"} ],
  "destaques": { "w3": {"tipo": "heroi", "cor": "destaque|positivo|negativo|dinheiro|info", "anim": "pop|slam|tremer|brilho|sobe|riscado|contar|pilula", "emoji": "😱"} },
  "zooms":   [ {"inicio": 0.78, "fim": 1.7, "escala": 1.18, "tipo": "punch|suave"} ],
  "flashes": [ {"t": 0.8, "forca": 0.55} ]
}
```
Todos os ids de palavras devem aparecer, em ordem, exatamente uma vez nos grupos.

## Estilos

- **viral** — caixa alta, Montserrat Black com contorno, palavra surge quando é falada, ativa em amarelo. Reels/TikTok/Hormozi, conteúdo energético, vendas.
- **premium** — Poppins com destaques em serifa itálica dourada, grupo entra com blur e as palavras acendem. Documentário, marca de luxo, storytelling, podcast elegante.
- **caixa** — pílula colorida atrás da palavra falada (karaokê). Tutoriais, educação, conteúdo leve.
Escolha pelo tom do vídeo se a pessoa não disser.

## Regras do diretor (o que torna a legenda "inteligente")

**Grupos (ritmo)**
- 2–3 palavras em fala rápida/energética, 3–5 em conversa, 4–6 em fala calma.
- Quebre no fim de frase, em pausa ≥ 0,15 s (olhe o vão entre `end` e o próximo `start`) e em fronteiras de sentido. Nunca separe artigo/preposição do seu substantivo ("de / um vídeo" ✗).
- `impacto` (palavra gigante no centro) só para o gancho e 1–3 viradas do vídeo: números chocantes, revelação, punchline. Nunca dois seguidos.

**Destaques (o quê)**
- Destaque ~1 palavra a cada 1–2 grupos; no máximo 1 `heroi` por grupo. Destacar tudo = não destacar nada.
- Destaque o portador do sentido: números e dados, a palavra-chave da promessa, o problema, o resultado, o contraste ("sem", "nunca", "grátis"), o nome do produto. Não destaque palavras funcionais.
- Cor pelo significado: `negativo` = dor/erro/perigo; `positivo` = ganho/solução/sucesso; `dinheiro` = preço, grátis, lucro, economia; `info` = conceitos e termos; `destaque` = ênfase geral.

**Animação (como)** — combine com a emoção
- `contar`: números com dígitos (90%, 3x, R$ 500) — sempre que o número for o ponto.
- `slam` + flash: punchlines, viradas, "mudou meu jogo".
- `pop`: dados e palavras positivas curtas.
- `tremer`: medo, choque, erro, "desistem", "perigo".
- `brilho`: promessa, transformação, a palavra mais importante do final.
- `sobe`: palavras de intensidade ("completamente", "absurdamente").
- `riscado`: o que é errado/antigo/negado ("legenda feia", "caro", "mito").

**Emojis** — no máximo 1 por grupo e em ~1/3 dos grupos, só onde reforçam emoção ou objeto concreto (😱 choque, 💸 dinheiro, 🔥 resultado, ⏱️ tempo, 👀 curiosidade, ✨ transformação, ❌/🤮 erro). Nunca em frases neutras.

**Câmera** — zooms nos picos, para dar ritmo de edição:
- `punch` (corte seco 1,12–1,22×) no gancho, punchlines e viradas, durando a palavra/frase de impacto.
- `suave` (1,06–1,12×) em trechos de construção e no CTA final.
- Deixe ≥ 1 s sem zoom entre eles; ~1 zoom a cada 3–5 s.
- `flash` (0,3–0,6) só junto de slams/viradas, máximo 1 a cada ~5 s.
- Com rosto no vídeo, o construtor detecta (YuNet) e centra o zoom no rosto e põe a legenda abaixo do queixo.

## Ajustes que a pessoa pode pedir
- "mais/menos destaques", "sem emoji", "sem zoom" → edite o plano e reconstrua.
- Cores da marca → `ajustes_estilo.papeis`; fonte → `ajustes_estilo.fonte` (fontes Google), `peso`.
- Formato 16:9 funciona igual (o construtor lê o tamanho do vídeo).
