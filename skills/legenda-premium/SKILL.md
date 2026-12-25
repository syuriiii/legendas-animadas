---
name: legenda-premium
description: Legendas premium com contraste de fontes (estilo pack pago de Premiere/CapCut, mas bonito e chique) em qualquer vídeo, usando o tscaps com 69 modelos próprios organizados em Favoritas (12), Especiais (15), Reservas (22) e Hollywood e ícones (20: fogo, raio, laser, terror, bomba, foguete, coroa...), mais 55 nativos. O Claude escolhe o modelo pelo tom do vídeo e marca as palavras-chave pelo significado. Use SEMPRE que pedirem legenda, legendar, caption, legenda animada/bonita/premium/viral, ou mandarem um vídeo para legendar.
---

# Legenda premium (tscaps + 69 modelos próprios)

Você é o diretor de arte da legenda. Duas decisões são suas e são o que faz a legenda ser "inteligente":
**qual modelo** combina com este vídeo e **quais palavras** carregam cada frase.

Tudo em `/home/user/editor/`:
- `tscaps/` editor (124 modelos), `ponte-tscaps/` comandos, `modelos-premium/` os 69 modelos (fichas, catálogo, prévias).
- Comando `tscaps <ferramenta> '<json>'` chama qualquer ferramenta do tscaps (as mesmas da skill `tscaps-editor`,
  cujos guias em `.claude/skills/tscaps-editor/references/` valem aqui; onde ela diz "chame a ferramenta X", rode `tscaps X '{...}'`).
  `tscaps list`, `tscaps help <ferramenta>`. Imagens de `render_frames` saem em `/tmp/tsc-img/` — abra e olhe.

## Fluxo

1. **Preparar**: `/home/user/editor/ponte-tscaps/preparar.sh <video>` (pt por padrão; `... <video> en` em inglês;
   `... <video> pt medium` com música alta). Imprime as palavras com índice. Leia o texto: corrija palavras mal ouvidas
   com `edit_words` (campo `text`) antes de seguir.
2. **Escolher o modelo** (abaixo). Se a pessoa nomeou um, use esse. `tscaps set_template '{"template":"<id>"}'`.
3. **Marcar palavras** (abaixo): escreva `marcas.json` na pasta de trabalho e rode `tscaps-marcar marcas.json`.
   Sempre DEPOIS do `set_template` (trocar de modelo pode re-dividir as frases).
4. **Olhar**: `tscaps render_frames '{"times":[t1,t2,t3,t4],"strip":true}'` em momentos com palavra-chave. Confira:
   cobre o rosto? lê bem sobre o fundo? Ajuste com `set_caption_position`, `set_style_controls` (cores, tamanho do
   destaque `tag-font-scale`) ou troque de modelo. Nunca diga que ficou bom sem ter olhado.
5. **Exportar**: `tscaps export_video '{"path":"<pasta>/<nome>_legendado.mp4"}'` (~1–2 s por segundo de vídeo).
   Se responder "still running", chame `tscaps wait_for_job '{"job":"<id>"}'` até terminar — não troque de modelo antes.
   Confira com ffprobe e entregue o arquivo.
   Ofereça em uma linha a versão em outro modelo (o segundo melhor), não mais que isso.

## Escolher o modelo

A coleção está organizada em 4 grupos em `/home/user/editor/modelos-premium/COLECAO.md` (leia antes de escolher;
detalhes de cada ficha em `CATALOGO.md`). No editor os nomes aparecem como `★ Véu · cinema elegante`.

1. **Se a pessoa nomeou um modelo** (pelo id ou pelo apelido: "no véu", "o do brilho", "o hacker"), use esse.
2. **Senão, escolha entre as ★ Favoritas** pelo tom da fala e o nicho:

| O vídeo é… | Favorita | Se não servir |
|---|---|---|
| storytelling premium, fala pausada, "bonito/chique/cinematográfico" sem mais nada | **veu** | lume, murmurio |
| conselho, negócios, marca pessoal (padrão na dúvida) | **seda** | cortina, vitrine |
| luxo, casamento, emoção, joia | **lume** | ouro, marfim |
| "com brilho", conquista, preço premium | **reluz** | ouro |
| revelação, palestra, frase de efeito | **holofote** | noir |
| editorial, moda, opinião com estética | **cortina** | atelie, capa |
| épico, trailer, esporte, fé, histórico | **trailer** | anamorfico, noir |
| "digitando", tech, IA, games, segredo | **decodifica** | fenda, aurora |
| noite, bar, festa, música, romântico | **neon** | noturno |
| dinheiro, finanças, vendas | **moeda** | manchete |
| viral de negócios, gancho forte, "viral" sem mais nada | **manchete** | impacto |
| entrevista, podcast, fundo claro ou poluído | **vitrine** | jornal |

3. **Use uma ★ Especial** quando o vídeo é claramente daquela ocasião: ouro (luxo), atelie (moda), marfim (afetivo),
   cinema (documentário), noir (drama), murmurio (narração), brisa (viagem), cristal (beleza), miragem (mistério),
   assinatura (marca de luxo), marcatexto (dica/tutorial com lista), essencial (aula/SaaS), anamorfico (sci-fi),
   pulsar (emoção/fitness), impacto (fitness/venda agressiva).
4. **Reservas** (capa, galeria, sussurro, caderno, dourado, noturno, jornal, confete, grafite, aurora, convergir, virada,
   rolagem, neblina, prisma, orbita, estrondo, varredura, queda, eco, ziper, fenda) só quando pedirem aquele efeito.
5. **Hollywood e ícones** quando pedirem "cinema", "Hollywood", "louca", "com ícone/emoji", ou o assunto da frase for
   exatamente o do efeito. Sempre com `emphasis` marcado: é a palavra-chave que dispara o efeito.

| Efeito de cinema | Quando | Com ícone animado | Quando |
|---|---|---|---|
| **chamas** (pega fogo) | polêmica, promoção quente, treino | **bomba** (cai e explode) | revelação, notícia bombástica |
| **raio** (cai do céu) | poder, virada, fé | **foguete** (voa com rastro) | crescimento, lançamento |
| **laser** (corta a palavra) | tech, ação, segredo | **grana** (saco e chuva de notas) | venda, faturamento, desconto |
| **terror** (susto e sangue) | erro grave, medo, história real | **coroa** (cai e encaixa) | autoridade, melhor do ano |
| **colosso** (ouro 3D) | prêmio, meta batida, abertura | **abducao** (disco voador puxa as letras) | curiosidade, loucura |
| **galaxia** (texto subindo no espaço) | "era uma vez", história | **claquete** (bate na fala) | bastidores, parte 1 |
| **quadrinhos** (balão de impacto) | humor, herói, infantil | **sirene** (luz vermelha e azul) | alerta, golpe, urgente |
| **holograma** (projeção azul) | IA, futuro, produto | **alvo** (mira trava) | meta, foco, estratégia |
| **letreiro** (placa com lâmpadas) | estreia, evento, convite | **paixao** (coração bate) | amor, gratidão, família |
| **projetor** (contagem do rolo) | nostalgia, antes e depois | **ideia** (lâmpada acende) | dica, sacada, ensino |

   O ícone é fixo de cada modelo: escolha pelo assunto do vídeo, e não use mais de um destes por vídeo.
   Em fundo claro evite `holograma`, `laser`, `galaxia` e `ideia`. `abducao`, `claquete` e `quadrinhos` são altos:
   confira se não cobrem o rosto.
6. Os 55 nativos do tscaps (`tscaps list_catalog '{"catalog":"all_templates"}'`) só para um visual que nenhum nosso tem.

Ajustes finos: fundo muito claro → `vitrine` ou modelos com contorno (`manchete`, `impacto`); evite `neon`,
`decodifica`, `cristal` e serifas finas sobre fundo claro. Fala muito rápida → evite os letra a letra (veu, lume,
decodifica…), prefira `seda`, `cortina`, `manchete`. Cores da marca → `set_style_controls` em `tag-color`/`accent-color`.
`holofote` só funciona com `emphasis` marcado na frase. Em `marcatexto` o destaque fica preto sobre amarelo.
Depois de entregar, ofereça em uma linha a alternativa da coluna "Se não servir".

## Marcar palavras (a inteligência)

Etiquetas: `emphasis` (palavra-chave: troca para a fonte de contraste), `number` (números com dígitos — junte com
`emphasis` quando o número for o ponto), `entity` (nomes próprios, marcas, produtos), `accent` (apoio: só muda de cor).

- **emphasis: no máximo 1 por frase**, e só onde há ponto: o resultado, a promessa, a dor, o contraste ("nunca",
  "grátis", "sem"), a palavra surpreendente, a conclusão. Destacar tudo = não destacar nada. Frases neutras ficam sem.
- Prefira palavras de conteúdo (substantivo, verbo forte, adjetivo vivo). Nunca artigo, preposição, "muito", "que".
- **accent**: 0–2 por frase, em palavras que dão ritmo mas não são o ponto (intensificadores, segundo termo de uma
  comparação). Em modelos editoriais calmos (`cinema`, `sussurro`, `ouro`) use pouco ou nada.
- O gancho (primeiros 3 s) quase sempre merece um destaque; a última frase/CTA também.
- Formato de `marcas.json`: `{"3": ["number","emphasis"], "22": ["emphasis"], "6": ["accent"]}` (índices de
  `tscaps-marcar --listar`).

## Personalizar / criar modelos novos

**Serifa padrão: Apple Garamond** (fonte do usuário, em `tscaps/apps/studio/src/styles/fontes-locais/`). Toda serifa de
texto dos modelos próprios é Apple Garamond, com espaçamento -1% (-0.01em) em caixa baixa e ar positivo em versal;
kerning e ligaduras sempre ligados. A regra está em `padrao_serifa()` no `gerar.py` — para trocar a serifa padrão,
mude `SERIFA_PADRAO` e rode o gerar. Se pedirem ajuste de espaçamento num vídeo só: `set_style_controls` no
espaçamento de letras. Nos modelos letra a letra (família do véu, decodifica, zíper) o kerning entre letras se perde
por construção; se o espaçamento incomodar num caso, prefira um modelo palavra a palavra (seda, cortina, reluz).

Os 20 modelos são fichas em `modelos-premium/modelos.py` (fonte base, fonte de contraste, cores, efeito: `brilho`,
`placa`, `adesivo`, `marca`, `sublinhado`; fala: `apaga`/`cor`; entrada: `rise-in`/`fade-in`/`pop-in`).
Os 29 cinematográficos ficam em `modelos-premium/cinematicos.py` (lista `CINE`; os movimentos em `MOV`, as saídas em `SAIDA`). Os 20 de Hollywood e ícones ficam em `modelos-premium/hollywood.py` (a mini-linguagem está no topo do arquivo) e os
ícones em `tscaps/presets/templates/_assets/icone-*.svg` (Fluent Emoji da Microsoft, MIT; trocar com `icones.py`). Fontes extras (Creepster, Limelight, Orbitron, Black Ops One, Instrument Serif, Cormorant, Bodoni Moda, Cinzel, Italiana, Gloock, Abril Fatface, Syne, Unbounded, Space Grotesk, Archivo, Outfit, Big Shoulders, League Gothic, Great Vibes, Allura, Pinyon Script, Yellowtail) estão em `fontes_novas_lista.py`.
Níveis e apelidos ficam em `modelos-premium/colecao.py` (promover/rebaixar = mudar o número). Modelos que mantêm a
serifa de display original (Bodoni, Playfair…) estão em `MANTER_SERIFA` no mesmo arquivo.
Para um modelo novo ou mudar um existente:
1. edite/adicione a ficha (fontes disponíveis: veja `FAMILIA` em `gerar.py`);
2. `python3 modelos-premium/gerar.py && ponte-tscaps/recompilar.sh`;
3. `modelos-premium/previas.sh <id>` gera a prévia (olhe o PNG) e `modelos-premium/posters.sh <id>` a miniatura da galeria;
   ponha o modelo num nível em `colecao.py`;
4. `ponte-tscaps/recompilar.sh` de novo para a miniatura entrar; `cd tscaps && pnpm templates:contract` deve passar;
5. regere o catálogo e acrescente o modelo na tabela acima.
6. **Guarde no repositório** (`/home/user/legendas-animadas`, público): rode `ponte-tscaps/salvar-alteracoes.sh`
   (copia o que mudou dentro do tscaps, sem a Apple Garamond), depois commit e push.
Ajuste pontual só para um vídeo (sem criar modelo): `set_style_controls`, `set_sheet_css`, `set_element_css`.

## Se algo falhar
- `tscaps` sem resposta → `ponte-tscaps/iniciar.sh` (log em `ponte-tscaps/ponte.log`). Depois de reiniciar, o
  projeto aberto se perde: rode `preparar.sh` de novo (a transcrição fica guardada).
- "editor is not built" → `ponte-tscaps/recompilar.sh`.
