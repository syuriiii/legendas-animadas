#!/usr/bin/env bash
# Copia para o repositório (tscaps-alteracoes/) só o que mudamos dentro do tscaps, sem a Apple Garamond.
# Rode depois de gerar.py / posters.sh / fontes_novas.py, antes do commit.
set -eo pipefail
T=/home/user/editor/tscaps; R=/home/user/legendas-animadas/tscaps-alteracoes; FL=apps/studio/src/styles/fontes-locais
rm -rf "$R"; mkdir -p "$R"
git -C $T rev-parse HEAD > "$R/BASE_COMMIT.txt"
git -C $T status --porcelain --untracked-files=all | awk '{print $2}' | grep -v "^$FL/" | while read -r f; do
  mkdir -p "$R/$(dirname "$f")"; cp "$T/$f" "$R/$f"
done
mkdir -p "$R/$FL"
# Substituta pública: o nome 'Apple Garamond' desenha a EB Garamond (livre) até você instalar a fonte original.
cat > "$R/$FL/apple-garamond.css" <<'CSS'
/* Substituta: sem os arquivos da Apple Garamond (fonte da Apple, uso pessoal, fora do repositório público),
   o nome 'Apple Garamond' usa a EB Garamond. O instalar.sh troca este arquivo pelo original se achar os .ttf em
   fontes-privadas/apple-garamond/. */
@font-face { font-family: 'Apple Garamond'; src: url('../../../node_modules/@fontsource-variable/eb-garamond/files/eb-garamond-latin-wght-normal.woff2') format('woff2'); font-weight: 300 700; font-style: normal; font-display: block; }
@font-face { font-family: 'Apple Garamond'; src: url('../../../node_modules/@fontsource-variable/eb-garamond/files/eb-garamond-latin-wght-italic.woff2') format('woff2'); font-weight: 300 700; font-style: italic; font-display: block; }
CSS
# O original (só texto, aponta para os .ttf que você fornece)
cp "$T/$FL/apple-garamond.css" "$R/$FL/apple-garamond-original.css.txt"
echo "$(find "$R" -type f | wc -l) arquivos em tscaps-alteracoes/ ($(du -sh "$R" | cut -f1))"
