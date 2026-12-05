source ../../comun.sh
construir
x 'corto-go --help'
x 'corto-rs --help'
x 'corto-go borrar x; echo "[codigo de salida: $?]"'
x 'corto-rs borrar x; echo "[codigo de salida: $?]"'
x 'corto-rs agregar; echo "[codigo de salida: $?]"'
x 'corto-rs help agregar'
