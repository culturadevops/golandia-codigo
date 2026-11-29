#!/bin/bash
# correr.sh — se ejecuta DENTRO de gl-cmp-banco:1. Imprime en markdown todo lo que sale en el vídeo.
# Cada tiempo es la mediana de 5 corridas (y se enseñan las 5).
set -u
cd /banco && rm -rf /tmp/b && mkdir /tmp/b && cp src/* /tmp/b/ && cd /tmp/b
GO=/usr/local/go-gc/bin/go
VECES=5

mediana() {  # mediana <etiqueta> <comando...>: corre 5 veces, saca «tiempo N ms»
  local etq="$1"; shift; local ts=()
  for i in $(seq $VECES); do
    local l; l=$("$@" 2>&1 | grep -o 'tiempo [0-9.]* ms' | grep -o '[0-9.]*' | head -1); ts+=("$l")
  done
  local m; m=$(printf '%s\n' "${ts[@]}" | sort -n | sed -n "$(( (VECES+1)/2 ))p")
  printf '| %s | %s ms | %s |\n' "$etq" "$m" "${ts[*]}"
}
tam() { stat -c %s "$1"; }
cuerpo() {  # cuerpo <binario> <símbolo>: las instrucciones de una función, sin bytes ni direcciones
  objdump -d --no-show-raw-insn -M intel "$1" | awk -v s="<$2>:" '$2==s{f=1;next} f&&/^$/{exit} f' | cut -f2- | sed 's/ \+/ /g'
}

echo "## 0 · Versiones"
echo '```'
echo '$ gcc --version | head -1';   gcc --version | head -1
echo '$ g++ --version | head -1';   g++ --version | head -1
echo '$ gccgo --version | head -1'; gccgo --version | head -1
echo '$ clang --version | head -1'; clang --version | head -1
echo '$ go version';                $GO version
echo '$ uname -m';                  uname -m
echo '```'

echo; echo "## 1 · gcc y g++: el mismo GCC, distinto frontend"
echo '```'
echo '$ ls -l /usr/local/bin/gcc /usr/local/bin/g++ /usr/local/bin/gccgo'
ls -l /usr/local/bin/gcc /usr/local/bin/g++ /usr/local/bin/gccgo | awk '{print $1, $5, $9}'
echo '$ gcc -print-prog-name=cc1';     gcc -print-prog-name=cc1
echo '$ g++ -print-prog-name=cc1plus'; g++ -print-prog-name=cc1plus
echo '$ gccgo -print-prog-name=go1';   gccgo -print-prog-name=go1
echo '$ gcc -### -c suma.c             (qué compilador llama)'
gcc -### -c suma.c 2>&1 | grep -oE '/(cc1|cc1plus|as) ' | tr -d '/ ' | sort -u
echo '$ g++ -### -x c++ -c suma.c      (qué compilador llama)'
g++ -### -x c++ -c suma.c 2>&1 | grep -oE '/(cc1|cc1plus|as) ' | tr -d '/ ' | sort -u
echo '```'

echo; echo "## 2 · El mismo suma.c, como C y como C++ (-O2)"
gcc -O2 -c suma.c -o suma_c.o
g++ -O2 -x c++ -c suma.c -o suma_cpp.o
echo '```'
echo '$ nm suma_c.o';   nm suma_c.o
echo '$ nm suma_cpp.o'; nm suma_cpp.o
echo '$ c++filt _Z4sumaPKii'; c++filt _Z4sumaPKii
echo "\$ instrucciones en suma_c.o:   $(objdump -d --no-show-raw-insn suma_c.o | grep -cP '^\s+[0-9a-f]+:')"
echo "\$ instrucciones en suma_cpp.o: $(objdump -d --no-show-raw-insn suma_cpp.o | grep -cP '^\s+[0-9a-f]+:')"
echo '$ diff de las instrucciones (sin direcciones)'
diff <(objdump -d --no-show-raw-insn suma_c.o | grep -P '^\s+[0-9a-f]+:' | cut -f2-) \
     <(objdump -d --no-show-raw-insn suma_cpp.o | grep -P '^\s+[0-9a-f]+:' | cut -f2-) && echo "(idénticas)"
echo '```'

echo; echo "## 3 · El mismo bucle.c con opciones distintas (mediana de $VECES)"
for o in O0 O1 O2 O3; do gcc -$o -o bucle_gcc_$o bucle.c; done
clang -O0 -o bucle_clang_O0 bucle.c; clang -O2 -o bucle_clang_O2 bucle.c
echo '```'
for x in gcc_O0 gcc_O2 clang_O2; do echo "\$ ./bucle_$x"; ./bucle_$x; done
echo '```'
echo "| binario | mediana | las $VECES corridas |"; echo "|---|---|---|"
for x in gcc_O0 gcc_O1 gcc_O2 gcc_O3 clang_O0 clang_O2; do mediana "$x" ./bucle_$x; done
echo; echo "| binario | bytes |"; echo "|---|---|"
for x in gcc_O0 gcc_O2 gcc_O3 clang_O2; do echo "| $x | $(tam bucle_$x) |"; done

echo; echo "## 4 · El ensamblador de la función suma (objdump -d -M intel)"
for x in gcc_O0 gcc_O2 gcc_O3 clang_O2; do
  echo; echo "### $x — $(cuerpo bucle_$x suma | grep -c .) instrucciones"
  echo '```'; cuerpo bucle_$x suma; echo '```'
done

echo; echo "## 5 · El mismo algoritmo: ordenar 5 millones de enteros (mediana de $VECES)"
gcc -O2 -o ordenar_c ordenar.c
g++ -O2 -o ordenar_cpp ordenar.cpp
g++ -O2 -DCON_QSORT -o ordenar_cpp_qsort ordenar.cpp
g++ -O0 -o ordenar_cpp_O0 ordenar.cpp
$GO build -o ordenar_go ordenar.go
echo '```'
for x in ordenar_c ordenar_cpp_qsort ordenar_cpp ordenar_go; do echo "\$ ./$x"; ./$x; done
echo '```'
echo "| programa | mediana | las $VECES corridas |"; echo "|---|---|---|"
mediana "C, gcc -O2, qsort" ./ordenar_c
mediana "C++, g++ -O2, qsort" ./ordenar_cpp_qsort
mediana "C++, g++ -O2, std::sort" ./ordenar_cpp
mediana "C++, g++ -O0, std::sort" ./ordenar_cpp_O0
mediana "Go 1.27, slices.Sort" ./ordenar_go

echo; echo "## 6 · Escribir 2 millones de líneas a /dev/null (g++ -O2, mediana de $VECES)"
g++ -O2 -o escribir escribir.cpp
echo "| modo | mediana | las $VECES corridas |"; echo "|---|---|---|"
for m in printf endl salto; do
  ts=(); for i in $(seq $VECES); do ts+=("$( ./escribir $m 2>&1 >/dev/null | grep -o '[0-9.]* ms' | grep -o '[0-9.]*')"); done
  md=$(printf '%s\n' "${ts[@]}" | sort -n | sed -n 3p); echo "| $m | $md ms | ${ts[*]} |"
done
echo; echo '```'
for m in printf endl salto; do
  n=$(strace -f -c -e trace=write ./escribir $m 2>&1 >/dev/null | awk '$NF=="write"{print $4}')
  echo "\$ strace -c -e trace=write ./escribir $m   → llamadas a write: $n"
done
echo '```'

echo; echo "## 7 · Excepciones contra código de error (g++ -O2)"
g++ -O2 -o excepciones excepciones.cpp
echo '```'; echo '$ ./excepciones'; ./excepciones; echo '```'
echo "Otras corridas (solo la línea de la excepción):"
for i in 1 2 3 4; do ./excepciones | grep lanzada; done | sed 's/^/- /'

echo; echo "## 8 · hola mundo: lo que arrastra cada uno"
gcc -O2 -o hola_c hola.c; g++ -O2 -o hola_cpp hola.cpp
gcc -O2 -static -o hola_c_static hola.c; g++ -O2 -static -o hola_cpp_static hola.cpp
$GO build -o hola_go hola.go
echo "| binario | bytes |"; echo "|---|---|"
for x in hola_c hola_cpp hola_c_static hola_cpp_static hola_go; do echo "| $x | $(tam $x) |"; done
echo '```'
echo '$ ldd hola_c';   ldd hola_c | awk '{print $1}'
echo '$ ldd hola_cpp'; ldd hola_cpp | awk '{print $1}'
echo '$ ldd hola_go';  ldd hola_go 2>&1 | head -1 | sed 's/^\s*//'
echo '```'

echo; echo "## 9 · Go: el mismo bucle con el compilador oficial y con gccgo (mediana de $VECES)"
$GO build -o bucle_go bucle.go
$GO build -gcflags='-N -l' -o bucle_go_sinopt bucle.go
gccgo -O0 -o bucle_gccgo_O0 bucle.go
gccgo -O2 -o bucle_gccgo_O2 bucle.go
echo '```'
for x in bucle_go bucle_gccgo_O2; do echo "\$ ./$x"; ./$x; done
echo '```'
echo "| binario | mediana | las $VECES corridas |"; echo "|---|---|---|"
mediana "go build (gc)" ./bucle_go
mediana "go build -gcflags='-N -l'" ./bucle_go_sinopt
mediana "gccgo -O0" ./bucle_gccgo_O0
mediana "gccgo -O2" ./bucle_gccgo_O2
echo; echo "| binario | bytes |"; echo "|---|---|"
for x in bucle_go bucle_go_sinopt bucle_gccgo_O2; do echo "| $x | $(tam $x) |"; done
echo '```'
echo '$ ldd bucle_gccgo_O2'; ldd bucle_gccgo_O2 | awk '{print $1}'
echo '```'

echo; echo "## 10 · Go: lo que decide el compilador (-gcflags=-m) y su ensamblador"
echo '```'; echo '$ go build -gcflags=-m inline.go'; $GO build -gcflags=-m -o /tmp/inline inline.go 2>&1; echo '```'
echo; echo "### go build — $($GO tool objdump -s 'main.suma$' bucle_go | grep -c 'bucle.go:') instrucciones de main.suma"
echo '```'; $GO tool objdump -s 'main.suma$' bucle_go | grep 'bucle.go:' | awk '{$1=""; $2=""; $3=""; print}' | sed 's/^ *//'; echo '```'
echo; echo "### go build -gcflags='-N -l' — $($GO tool objdump -s 'main.suma$' bucle_go_sinopt | grep -c 'bucle.go:') instrucciones de main.suma"
SYM=$(nm bucle_gccgo_O2 | awk '$3 ~ /^main\.suma/{print $3; exit}')
echo; echo "### gccgo -O2 — símbolo: $SYM — $(cuerpo bucle_gccgo_O2 "$SYM" | grep -c .) instrucciones"
echo '```'; echo '$ nm bucle_gccgo_O2 | grep main.suma'; nm bucle_gccgo_O2 | grep 'main\.suma'; cuerpo bucle_gccgo_O2 "$SYM"; echo '```'

echo; echo "## 11 · gccgo y el Go de hoy"
echo '```'
echo '$ /usr/local/bin/go version     (el go que trae gccgo)'; /usr/local/bin/go version
echo '$ gccgo -O2 -o nuevo nuevo.go'; gccgo -O2 -o nuevo_gccgo nuevo.go 2>&1 | grep error
echo '$ go build -o nuevo nuevo.go && ./nuevo   (el oficial)'; $GO build -o nuevo_go nuevo.go && ./nuevo_go
echo '```'
