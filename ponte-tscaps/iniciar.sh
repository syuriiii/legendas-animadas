#!/usr/bin/env bash
# Liga (ou religa) a ponte do tscaps e espera ela responder.
pkill -f "node servidor.mjs" 2>/dev/null || true
sleep 1
cd /home/user/editor/ponte-tscaps
nohup node servidor.mjs > ponte.log 2>&1 &
for i in $(seq 1 30); do
  if [ "$(tscaps list 2>/dev/null | wc -l)" -gt 10 ]; then echo "ponte pronta"; exit 0; fi
  sleep 1
done
echo "ponte não respondeu; veja /home/user/editor/ponte-tscaps/ponte.log"; exit 1
