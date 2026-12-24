#!/usr/bin/env bash
# Prepara um vídeo para legendar: copia para editor/videos/<nome>/, liga a ponte,
# transcreve (WhisperX) e abre no tscaps.
# Uso: preparar.sh <video> [idioma=pt] [modelo=small]
set -eo pipefail
ORIG=$(realpath "$1"); IDIOMA=${2:-pt}; MODELO=${3:-small}
NOME=$(basename "${ORIG%.*}")
TRAB="/home/user/editor/videos/$NOME"; mkdir -p "$TRAB"
VIDEO="$TRAB/original.${ORIG##*.}"
[ "$ORIG" = "$VIDEO" ] || cp -n "$ORIG" "$VIDEO"
tscaps list >/dev/null 2>&1 || /home/user/editor/ponte-tscaps/iniciar.sh
if [ ! -s "$TRAB/palavras.json" ]; then
  /home/user/editor/.venv/bin/python -I /home/user/editor/legenda-ia/transcrever.py "$VIDEO" "$TRAB/palavras.json" \
    --idioma "$IDIOMA" --modelo "$MODELO" 2>/dev/null | tail -1
fi
python3 -c "import json;json.dump({'words':json.load(open('$TRAB/palavras.json'))},open('$TRAB/palavras_tscaps.json','w'),ensure_ascii=False)"
SAIDA=$(tscaps open_video "{\"video\":\"$VIDEO\",\"subtitles\":\"$TRAB/palavras_tscaps.json\",\"language\":\"$IDIOMA\"}")
if ! grep -q '"ready"' <<<"$SAIDA"; then echo "ERRO ao abrir no tscaps:"; echo "$SAIDA"; exit 1; fi
grep -E 'durationSec|"width"|"height"|segments' <<<"$SAIDA"
echo "--- palavras (índice:texto) ---"
tscaps-marcar --listar
echo "--- pasta de trabalho: $TRAB"
