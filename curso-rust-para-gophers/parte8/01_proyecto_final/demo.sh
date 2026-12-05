source ../../comun.sh
unset CARGO_TARGET_DIR
export CARGO_TARGET_DIR=/cache/target/p8_resumen
rm -rf /tmp/t8 && mkdir -p /tmp/t8 && cp -r go /tmp/t8/resumen-go && cp -r rust /tmp/t8/resumen-rs && cp -r generador /tmp/t8/
cd /tmp/t8
echo "# los logs de prueba: 8 archivos de 1.000.000 de líneas, siempre los mismos"
x 'cd generador && go run . ../logs 8 1000000'
x 'wc -l logs/*.log'
x 'head -3 logs/1.log'
x 'du -sh logs'
echo "# compilar los dos"
x 'cd resumen-go && go build -o ../resumen-go-bin .'
x 'cd resumen-rs && cargo build -q --release && cp $CARGO_TARGET_DIR/release/resumen ../resumen-rs-bin'
mv resumen-go-bin resumen-go.bin; mv resumen-rs-bin resumen-rs.bin
ln -s /tmp/t8/resumen-go.bin /usr/local/bin/resumen-go; ln -s /tmp/t8/resumen-rs.bin /usr/local/bin/resumen-rs
echo "# los dos, con los mismos archivos"
x 'resumen-go logs/*.log'
x 'resumen-rs logs/*.log'
x 'diff <(resumen-go logs/*.log) <(resumen-rs logs/*.log) && echo "las dos salidas son idénticas"'
echo "# un archivo que no existe"
x 'resumen-go logs/1.log logs/no-existe.log; echo "[codigo de salida: $?]"'
x 'resumen-rs logs/1.log logs/no-existe.log; echo "[codigo de salida: $?]"'
echo "# los tests"
x 'cd resumen-go && go test ./...'
x 'cd resumen-rs && cargo test -q 2>&1 | grep "test result"'
echo "# tiempo y memoria, dos corridas"
for vuelta in 1 2; do
	echo "# corrida $vuelta"
	x '/usr/bin/time -f "%e s · %M KB de memoria máxima" resumen-go logs/*.log > /dev/null'
	x '/usr/bin/time -f "%e s · %M KB de memoria máxima" resumen-rs logs/*.log > /dev/null'
done
echo "# tamaño del binario y líneas de código (sin tests)"
x 'ls -l resumen-go.bin resumen-rs.bin | awk "{print \$5, \$9}"'
x 'cat resumen-go/linea.go resumen-go/resumen.go resumen-go/secciones.go resumen-go/main.go | grep -cv "^\s*$"'
x 'sed "/#\[cfg(test)\]/,\$d" resumen-rs/src/linea.rs | cat - resumen-rs/src/resumen.rs resumen-rs/src/secciones.rs resumen-rs/src/main.rs | grep -cv "^\s*$"'
