#!/bin/bash
# diag2.sh — golandia 1016. Starship no lanza `git status` (diag.sh): ¿dónde se le van los ms en el repo grande?
# Módulo por módulo (starship module X) y el desglose que da cada herramienta (starship timings, oh-my-posh debug).
set -u
export HOME=/root
W=/w
mkdir -p $W/grande && cd $W/grande && git init -q && for d in $(seq 1 500); do mkdir d$d; for i in $(seq 1 100); do
  echo "archivo $d $i" > d$d/f$i.txt; done; done && git add -A && git commit -qm uno \
  && for d in $(seq 1 20); do echo cambio >> d$d/f1.txt; done && for i in $(seq 1 10); do echo nuevo > nuevo$i.txt; done
echo "REPO grande archivos=$(git ls-files | wc -l)"
export STARSHIP_CONFIG=/cfg/starship.toml
hyperfine -N --warmup 5 --runs 60 --export-json /tmp/m.json \
  -n "starship module directory" "starship module directory" \
  -n "starship module git_branch" "starship module git_branch" \
  -n "starship module git_status" "starship module git_status" \
  -n "starship prompt (todo)" "starship prompt --status=0" > /tmp/m.txt 2>&1 || { echo "ERROR hyperfine"; cat /tmp/m.txt; }
jq -r '.results[] | "TMOD \(.command) | mediana_ms=\(.median*1000)"' /tmp/m.json
echo "--- starship timings"
starship timings 2>&1 | sed 's/\x1b\[[0-9;]*[a-zA-Z]//g' | sed 's/^/TIMINGS /'
echo "--- oh-my-posh debug"
oh-my-posh debug --shell bash --config /cfg/omp.json 2>&1 | sed 's/\x1b\[[0-9;]*[a-zA-Z]//g' | grep -iE "segment|git|path|status|ms|µs" | head -30 | sed 's/^/DEBUG /'
echo FIN
