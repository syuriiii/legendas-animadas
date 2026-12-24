#!/usr/bin/env bash
# Renderiza uma prévia de cada modelo no vídeo de teste (precisa da ponte rodando).
# Uso: previas.sh [modelo ...]   (sem argumentos = todos)
# As miniaturas da galeria saem de posters.sh (quadro com tudo assentado).
set -e
T=/home/user/editor/legenda-ia/teste
OUT=/home/user/editor/modelos-premium/previas
mkdir -p "$OUT"
tscaps open_video "{\"video\":\"$T/video_teste.mp4\",\"subtitles\":\"$T/palavras_tscaps.json\",\"language\":\"pt\"}" >/dev/null
IDS=${@:-$(python3 -c "import sys;sys.path.insert(0,'/home/user/editor/modelos-premium');from modelos import MODELOS;print(' '.join(m['id'] for m in MODELOS))")}
for id in $IDS; do
  tscaps set_template "{\"template\":\"$id\"}" >/dev/null
  tscaps-marcar "$T/marcas.json" >/dev/null
  tscaps render_frames '{"times":[1.0,7.55,11.4,17.9],"strip":true,"maxSidePx":540}' >/dev/null
  cp /tmp/tsc-img/render_frames-1.png "$OUT/$id.png"
  echo "ok $id"
done
