#!/bin/bash
# diag.sh — golandia 1016. ¿Por qué Starship tarda más en el repo grande? Qué comandos git lanza cada uno (con argumentos)
# y cuánto cuesta cada uno por separado. Mismo repo que medir.sh. Se ejecuta DENTRO de la imagen gl-ser-1016-prompt:1.
set -u
export HOME=/root
W=/w
mkdir -p $W/grande && cd $W/grande && git init -q && for d in $(seq 1 500); do mkdir d$d; for i in $(seq 1 100); do
  echo "archivo $d $i" > d$d/f$i.txt; done; done && git add -A && git commit -qm uno \
  && for d in $(seq 1 20); do echo cambio >> d$d/f1.txt; done && for i in $(seq 1 10); do echo nuevo > nuevo$i.txt; done
echo "REPO grande archivos=$(git ls-files | wc -l)"
export STARSHIP_CONFIG=/cfg/starship.toml
for h in starship omp; do
  if [ $h = starship ]; then C="starship prompt --status=0"; else C="oh-my-posh print primary --shell bash --status 0 --config /cfg/omp.json"; fi
  strace -f -qq -s 300 -e trace=execve -o /tmp/st.txt $C > /dev/null 2>&1
  grep -v ENOENT /tmp/st.txt | grep 'execve(' | grep -v "execve(\"/usr/local/bin" | sed 's/^[0-9]* *//; s/, 0x.*//; s/execve("[^"]*", //' | while read -r l; do echo "GIT $h $l"; done
done
# cada comando git, solo, con hyperfine
hyperfine -N --warmup 5 --runs 60 --export-json /tmp/g.json \
  -n "git status --porcelain=2 (como Starship)" "git -C /w/grande --no-optional-locks status --porcelain=2" \
  -n "git status -unormal --branch --porcelain=2 (como omp)" "git -C /w/grande --no-optional-locks status -unormal --branch --porcelain=2" \
  -n "git rev-parse (barato)" "git -C /w/grande rev-parse --git-dir" > /tmp/g.txt 2>&1 || { echo "ERROR hyperfine"; cat /tmp/g.txt; }
jq -r '.results[] | "TGIT \(.command) | mediana_ms=\(.median*1000)"' /tmp/g.json
echo FIN
