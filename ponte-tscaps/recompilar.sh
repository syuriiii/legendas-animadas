#!/usr/bin/env bash
# Recompila o tscaps (depois de criar/editar modelos) e reinicia a ponte.
set -e
cd /home/user/editor/tscaps
pnpm presets:build >/dev/null
pnpm --filter ./apps/studio exec vite build >/dev/null 2>&1
cd apps/studio
pnpm tsx --tsconfig tsconfig.mcp.json mcp/write-operations.ts --browser /opt/pw-browsers/chromium | tail -1
/home/user/editor/ponte-tscaps/iniciar.sh
