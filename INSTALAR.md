# Legendas premium — como instalar

Repositório com a skill `legenda-premium`, os 69 modelos (Favoritas, Especiais, Reservas, Hollywood e ícones), as fontes extras, a ponte de
comandos do tscaps e o transcritor WhisperX.

## Numa sessão nova do Claude Code (nuvem)
1. Abra a sessão com este repositório selecionado.
2. Peça: **"roda o instalar.sh"**. Ele:
   - copia tudo para `/home/user/editor`;
   - baixa o tscaps oficial na versão exata em que os modelos foram feitos e aplica as nossas alterações;
   - instala a ponte, os comandos `tscaps` / `tscaps-preparar` / `tscaps-marcar` e o WhisperX;
   - compila o editor.
   Leva alguns minutos. Precisa de rede liberada para GitHub, npm e PyPI.
3. Depois é só mandar o vídeo e dizer **"legenda esse vídeo"**.

## No seu computador (Mac/Linux)
Precisa de node 22+, pnpm, python 3.10+, ffmpeg e Chromium. Os scripts usam o caminho `/home/user/editor`: no Mac,
crie essa pasta ou troque o caminho nos scripts. Indique o Chromium com `TSCAPS_BROWSER=/caminho/do/chromium bash instalar.sh`.

## O que tem aqui
| Pasta | Conteúdo |
|---|---|
| `skills/legenda-premium/` | A skill principal (como escolher modelo, marcar palavras, exportar) |
| `skills/legenda-inteligente/` | Versão alternativa em HyperFrames (número contando, zoom, flash, emoji) |
| `modelos-premium/` | `COLECAO.md` (guia rápido), `colecao.py` (níveis), fichas, gerador, prévias |
| `tscaps-alteracoes/` | Só o que mudamos dentro do tscaps: modelos gerados, miniaturas, registro das fontes (atualize com `ponte-tscaps/salvar-alteracoes.sh`) |
| `ponte-tscaps/` | Comandos de linha para usar o tscaps sem abrir o editor |
| `legenda-ia/` | Transcritor WhisperX, versão HyperFrames e vídeo de teste |

## Atenção
- A **Apple Garamond** é uma fonte da Apple, de uso pessoal: **não** está neste repositório (ele é público). Sem ela, os
  modelos usam a EB Garamond no lugar. Para a original: antes de rodar o `instalar.sh`, ponha os 6 arquivos `.ttf` em
  `fontes-privadas/apple-garamond/` (essa pasta é ignorada pelo git e nunca é enviada).
- O tscaps é de outro autor (github.com/francozanardi/tscaps): este repositório não inclui o código dele.
