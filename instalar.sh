#!/usr/bin/env bash
# Instala o pacote de legendas premium numa sessão nova (Claude Code na nuvem ou Linux/Mac com node, pnpm, python3, ffmpeg).
# Tudo vai para /home/user/editor (os scripts usam esse caminho). Uso:  bash instalar.sh
set -eo pipefail
AQUI=$(cd "$(dirname "$0")" && pwd); E=/home/user/editor
mkdir -p $E/.claude/skills $E/legenda-ia $E/videos
echo "== 1/5 arquivos"
cp -r "$AQUI/skills/legenda-premium" "$AQUI/skills/legenda-inteligente" $E/.claude/skills/
cp -r "$AQUI/modelos-premium" "$AQUI/ponte-tscaps" $E/
cp -r "$AQUI/legenda-ia/." $E/legenda-ia/
cp "$AQUI/LEIA-ME-workspace.md" $E/LEIA-ME.md
echo "== 2/5 tscaps (código oficial + nossas alterações)"
if [ ! -d $E/tscaps/.git ]; then git clone -q https://github.com/francozanardi/tscaps $E/tscaps; fi
if [ -d "$AQUI/tscaps-alteracoes" ]; then
  git -C $E/tscaps checkout -q "$(cat "$AQUI/tscaps-alteracoes/BASE_COMMIT.txt")"
  cp -r "$AQUI/tscaps-alteracoes/." $E/tscaps/ && rm -f $E/tscaps/BASE_COMMIT.txt
  FL=$E/tscaps/apps/studio/src/styles/fontes-locais
  if ls "$AQUI"/fontes-privadas/apple-garamond/*.ttf >/dev/null 2>&1; then
    mkdir -p $FL/apple-garamond && cp "$AQUI"/fontes-privadas/apple-garamond/*.ttf $FL/apple-garamond/
    cp $FL/apple-garamond-original.css.txt $FL/apple-garamond.css
    echo "   Apple Garamond original instalada"
  else
    echo "   Apple Garamond ausente: usando EB Garamond no lugar (ponha os .ttf em fontes-privadas/apple-garamond/)"
  fi
else
  echo "   (sem tscaps-alteracoes/ neste repositório: os modelos não entram no editor; veja INSTALAR.md)"
fi
(cd $E/tscaps && pnpm install --frozen-lockfile=false >/dev/null)
cp -r $E/tscaps/skills/tscaps-editor $E/.claude/skills/ 2>/dev/null || true
echo "== 3/5 ponte e comandos"
(cd $E/ponte-tscaps && npm install --silent)
ln -sf $E/ponte-tscaps/tscaps /usr/local/bin/tscaps
ln -sf $E/ponte-tscaps/marcar.py /usr/local/bin/tscaps-marcar
ln -sf $E/ponte-tscaps/preparar.sh /usr/local/bin/tscaps-preparar
echo "== 4/5 transcrição (WhisperX)"
[ -x $E/.venv/bin/python ] || python3 -m venv $E/.venv
$E/.venv/bin/pip install -q "whisperx==3.8.6"
echo "== 5/5 compilar o editor com os 69 modelos"
BR=${TSCAPS_BROWSER:-/opt/pw-browsers/chromium}
sed -i "s|/opt/pw-browsers/chromium|$BR|g" $E/ponte-tscaps/recompilar.sh $E/ponte-tscaps/servidor.mjs
$E/ponte-tscaps/recompilar.sh
echo "Pronto. Mande um vídeo e diga: legenda esse vídeo."
