# Editor de vídeo com IA — mapa da pasta

## Como usar
Mande o vídeo no chat e diga **"legenda esse vídeo"**. Pode dizer também o modelo ("no ouro") ou o clima
("bem chique", "viral", "pra casamento"). A skill `legenda-premium` escolhe o modelo, marca as palavras-chave e
entrega o MP4.

## Pastas
| Pasta | O que tem |
|---|---|
| `tscaps/` | Editor de legendas (código-fonte compilado aqui), com 104 modelos: 55 nativos + 20 premium + 29 cinematográficos |
| `modelos-premium/` | Os 49 modelos (guia: `COLECAO.md`): `colecao.py` (níveis), `modelos.py` (20 fichas), `cinematicos.py` (29 com animação própria), `fontes_novas.py` (18 fontes extras), `gerar.py`, `CATALOGO.md`, `previas/` (imagens de cada um) |
| `ponte-tscaps/` | Comandos: `tscaps` (chama o editor), `tscaps-preparar` (transcreve e abre um vídeo), `tscaps-marcar`, `iniciar.sh`, `recompilar.sh` |
| `videos/<nome>/` | Um vídeo por pasta: original, transcrição, marcações e os MP4 legendados |
| `legenda-ia/` | Versão alternativa em HyperFrames (número contando, zoom, flash, emoji animado) e o transcritor WhisperX |
| `ferramentas/ghost-editor/` | Editor completo de Reels (escolhe tomadas, corta pausas, B-roll). Feito para Mac: instalar no seu computador |
| `repos/`, `models/`, `.venv/` | As 11 ferramentas de IA do vídeo (WhisperX, SAM 2, Demucs, Depth Anything, BEN2…) e seus modelos |
| `.claude/skills/` | Skills: `legenda-premium` (principal), `tscaps-editor`, `legenda-inteligente`, HyperFrames, Remotion |

## Os 49 modelos próprios — organizados
Guia rápido: **`modelos-premium/COLECAO.md`**. Folhas com a cara de todos: `modelos-premium/previas/colecao_favoritas.jpg`,
`colecao_especiais.jpg`, `colecao_reservas.jpg`. No editor aparecem como `★ Véu · cinema elegante`, favoritas primeiro.

- **★ Favoritas (12):** veu, seda, lume, reluz, holofote, cortina, trailer, decodifica, neon, moeda, manchete, vitrine.
- **Especiais (15):** ouro, atelie, marfim, cinema, noir, murmurio, brisa, cristal, miragem, assinatura, marcatexto,
  essencial, anamorfico, pulsar, impacto.
- **Reservas (22):** capa, galeria, sussurro, caderno, dourado, noturno, jornal, confete, grafite, aurora, convergir,
  virada, rolagem, neblina, prisma, orbita, estrondo, varredura, queda, eco, ziper, fenda.

Arquivos: `colecao.py` (níveis e apelidos), `modelos.py` (20 fichas), `cinematicos.py` (29 com animação própria),
`gerar.py` (gera tudo), `previas.sh` (prévias), `posters.sh` (miniaturas), `fontes_novas.py` (fontes extras).

## Fonte padrão
Apple Garamond (enviada por você) é a serifa padrão dos modelos próprios, com espaçamento -1%. Oito modelos
mantêm a serifa de display que dá a cara deles (ouro, atelie, capa, cortina, virada, brisa, convergir, miragem) e
o trailer segue em Cinzel. É uma fonte
da Apple, de uso pessoal: ao subir para o GitHub, use repositório **privado** ou deixe a pasta
`tscaps/apps/studio/src/styles/fontes-locais/` de fora.

## Atenção
Esta sessão roda num servidor temporário: tudo some quando ela termina. Para guardar, suba os seus arquivos
(`modelos-premium/`, as mudanças de fontes em `tscaps/apps/studio/src`, `ponte-tscaps/`, `.claude/skills/legenda-premium/`, `legenda-ia/`) num repositório seu do GitHub.
