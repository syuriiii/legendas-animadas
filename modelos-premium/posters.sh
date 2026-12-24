#!/usr/bin/env bash
# Miniaturas da galeria (360x640): projeto de 2 palavras com tempo de sobra, quadro com tudo já assentado.
# Uso: posters.sh [modelo ...]   (sem argumentos = todos os da coleção)
set -e
P=/home/user/editor/modelos-premium/poster; T=/home/user/editor/legenda-ia/teste
tscaps open_video "{\"video\":\"$T/video_teste.mp4\",\"subtitles\":\"$P/palavras_tscaps.json\",\"language\":\"pt\"}" >/dev/null
IDS=${@:-$(python3 -c "import sys;sys.path.insert(0,'/home/user/editor/modelos-premium');from colecao import COLECAO;print(' '.join(COLECAO))")}
echo '{"1":["emphasis"]}' > $P/marcas.json
for id in $IDS; do
  tscaps set_template "{\"template\":\"$id\"}" >/dev/null
  tscaps-marcar $P/marcas.json >/dev/null
  tscaps render_frames '{"times":[1.95],"maxSidePx":640}' >/dev/null
  python3 -c "from PIL import Image;Image.open('/tmp/tsc-img/render_frames-1.png').convert('RGB').resize((360,640)).save('/home/user/editor/tscaps/apps/studio/public/templates/$id.jpg',quality=85)"
  echo "ok $id"
done
