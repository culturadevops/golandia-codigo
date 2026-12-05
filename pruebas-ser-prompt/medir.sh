#!/bin/bash
# medir.sh — oh-my-posh (Go) contra Starship (Rust) dibujando el prompt. Se ejecuta DENTRO del contenedor (2 CPU, 1 GiB).
# Escribe líneas «CLAVE ...» que lee investigacion/pruebas_ser_prompt.py. Nada de esto se manda a /dev/null sin leerlo.
set -u
export HOME=/root
W=/w
mkdir -p $W
RUNS=${RUNS:-60}

echo "VERSION omp $(oh-my-posh version)"
echo "VERSION starship $(starship --version | head -1)"
echo "VERSION git $(git --version)"
echo "BINARIO omp $(stat -c %s /usr/local/bin/oh-my-posh)"
echo "BINARIO starship $(stat -c %s /usr/local/bin/starship)"

# ── los tres sitios donde se dibuja el prompt ──
mkdir -p $W/vacio
mkdir -p $W/chico && cd $W/chico && git init -q && for i in $(seq 1 200); do echo "linea $i" > f$i.txt; done \
  && git add -A && git commit -qm uno && echo cambio >> f1.txt && echo nuevo > nuevo.txt
mkdir -p $W/grande && cd $W/grande && git init -q && for d in $(seq 1 500); do mkdir d$d; for i in $(seq 1 100); do
  echo "archivo $d $i" > d$d/f$i.txt; done; done && git add -A && git commit -qm uno \
  && for d in $(seq 1 20); do echo cambio >> d$d/f1.txt; done && for i in $(seq 1 10); do echo nuevo > nuevo$i.txt; done
echo "REPO grande archivos=$(git -C $W/grande ls-files | wc -l) cambiados=$(git -C $W/grande status --porcelain | grep -c '^ M') nuevos=$(git -C $W/grande status --porcelain | grep -c '^??')"
echo "REPO chico archivos=$(git -C $W/chico ls-files | wc -l) cambiados=$(git -C $W/chico status --porcelain | grep -c '^ M') nuevos=$(git -C $W/chico status --porcelain | grep -c '^??')"

: > /cfg/vacio.toml
omp()  { oh-my-posh print primary --shell bash --status 0 "$@"; }

# ── 0 · ¿dibujan lo mismo? (texto sin colores) ──
limpia() { sed -e 's/\x1b\[[0-9;]*[a-zA-Z]//g' -e 's/\\\[//g; s/\\\]//g' | tr -d '\n'; }
for s in vacio chico grande; do
  cd $W/$s
  echo "PROMPT equivalente $s starship |$(STARSHIP_CONFIG=/cfg/starship.toml starship prompt --status=0 | limpia)|"
  echo "PROMPT equivalente $s omp |$(omp --config /cfg/omp.json | limpia)|"
  echo "PROMPT defecto $s starship |$(STARSHIP_CONFIG=/cfg/vacio.toml starship prompt --status=0 | limpia)|"
  echo "PROMPT defecto $s omp |$(omp | limpia)|"
done

# ── 1 · tiempo de dibujar el prompt (hyperfine, sin shell intermedio) ──
for cfg in equivalente defecto; do
  for s in vacio chico grande; do
    cd $W/$s
    if [ $cfg = equivalente ]; then export STARSHIP_CONFIG=/cfg/starship.toml; OC="--config /cfg/omp.json"; else export STARSHIP_CONFIG=/cfg/vacio.toml; OC=""; fi
    hyperfine -N --warmup 5 --runs $RUNS --export-json /tmp/h.json \
      -n starship "starship prompt --status=0" \
      -n omp "oh-my-posh print primary --shell bash --status 0 $OC" > /tmp/h.txt 2>&1 || { echo "ERROR hyperfine $cfg $s"; cat /tmp/h.txt; }
    jq -r --arg c $cfg --arg s $s '.results[] | "TIEMPO \($c) \($s) \(.command) media_ms=\(.mean*1000) mediana_ms=\(.median*1000) min_ms=\(.min*1000) max_ms=\(.max*1000)"' /tmp/h.json
  done
done

# ── 2 · memoria máxima (GNU time, mediana de 9) y procesos que lanza (strace execve), en el repo grande ──
cd $W/grande
for cfg in equivalente defecto; do
  if [ $cfg = equivalente ]; then export STARSHIP_CONFIG=/cfg/starship.toml; OC="--config /cfg/omp.json"; else export STARSHIP_CONFIG=/cfg/vacio.toml; OC=""; fi
  for h in starship omp; do
    if [ $h = starship ]; then C="starship prompt --status=0"; else C="oh-my-posh print primary --shell bash --status 0 $OC"; fi
    ms=""; for i in $(seq 1 9); do ms="$ms $( { /usr/bin/time -f %M $C > /dev/null; } 2>&1 | tail -1 )"; done
    echo "MEMORIA $cfg $h kb=$(echo $ms | tr ' ' '\n' | sort -n | sed -n 5p) todas=[$ms ]"
    strace -f -qq -e trace=execve -o /tmp/st.txt $C > /dev/null 2>&1
    progs=$(grep -v ENOENT /tmp/st.txt | grep -o 'execve("[^"]*"' | sed 's/execve("//; s/"//' | xargs -n1 basename | sort | uniq -c | tr '\n' ';' | tr -s ' ')
    echo "PROCESOS $cfg $h total=$(grep -v ENOENT /tmp/st.txt | grep -c 'execve(') [$progs]"
  done
done

# ── 3 · arranque de la shell: generar el script de init ──
cd $W/vacio
hyperfine -N --warmup 3 --runs $RUNS --export-json /tmp/i.json \
  -n starship "starship init bash --print-full-init" \
  -n omp "oh-my-posh init bash --config /cfg/omp.json" > /tmp/i.txt 2>&1 || { echo "ERROR init"; cat /tmp/i.txt; }
jq -r '.results[] | "INIT \(.command) media_ms=\(.mean*1000) mediana_ms=\(.median*1000)"' /tmp/i.json
echo FIN
