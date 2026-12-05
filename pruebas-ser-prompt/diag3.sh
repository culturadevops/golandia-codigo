#!/bin/bash
# diag3.sh — golandia 1016. Starship calcula el estado de git dentro del proceso (gix 0.89); su opción
# [git_status] use_git_executable = true le hace llamar a git, como oh-my-posh. ¿Cambia el tiempo en el repo grande?
# Comprueba antes que el prompt sale igual con y sin la opción.
set -u
export HOME=/root
W=/w
mkdir -p $W/grande && cd $W/grande && git init -q && for d in $(seq 1 500); do mkdir d$d; for i in $(seq 1 100); do
  echo "archivo $d $i" > d$d/f$i.txt; done; done && git add -A && git commit -qm uno \
  && for d in $(seq 1 20); do echo cambio >> d$d/f1.txt; done && for i in $(seq 1 10); do echo nuevo > nuevo$i.txt; done
echo "REPO grande archivos=$(git ls-files | wc -l)"
cp /cfg/starship.toml /tmp/conexe.toml && printf '\n[git_status]\nuse_git_executable = true\n' >> /tmp/conexe.toml
limpia() { sed -e 's/\x1b\[[0-9;]*[a-zA-Z]//g' -e 's/\\\[//g; s/\\\]//g' | tr -d '\n'; }
echo "PROMPT gix |$(STARSHIP_CONFIG=/cfg/starship.toml starship prompt --status=0 | limpia)|"
echo "PROMPT conexe |$(STARSHIP_CONFIG=/tmp/conexe.toml starship prompt --status=0 | limpia)|"
strace -f -qq -s 300 -e trace=execve -o /tmp/st.txt env STARSHIP_CONFIG=/tmp/conexe.toml starship prompt --status=0 > /dev/null 2>&1
grep -v ENOENT /tmp/st.txt | grep 'execve(' | grep -E '"git"|/git"' | sed 's/^[0-9]* *//; s/, 0x.*//; s/execve("[^"]*", //' | sed 's/^/GIT conexe /'
for vuelta in 1 2; do
  hyperfine -N --warmup 5 --runs 60 --export-json /tmp/x.json \
    -n "starship (gix, por defecto)" "env STARSHIP_CONFIG=/cfg/starship.toml starship prompt --status=0" \
    -n "starship (use_git_executable)" "env STARSHIP_CONFIG=/tmp/conexe.toml starship prompt --status=0" \
    -n "oh-my-posh" "oh-my-posh print primary --shell bash --status 0 --config /cfg/omp.json" > /tmp/x.txt 2>&1 || { echo "ERROR hyperfine"; cat /tmp/x.txt; }
  jq -r --arg v $vuelta '.results[] | "TEXE vuelta=\($v) \(.command) | mediana_ms=\(.median*1000) media_ms=\(.mean*1000)"' /tmp/x.json
done
echo FIN
