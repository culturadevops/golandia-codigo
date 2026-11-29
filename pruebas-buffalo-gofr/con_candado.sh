#!/bin/bash
# Corre las dos corridas del banco, cada una con el candado _logs/banco.lock (en la raíz del repo) (mkdir atómico).
# Con el candado tomado ningún bucle de producir arranca otro vídeo; si ya había uno vivo, se espera a que termine.
cd "$(dirname "$0")" || exit 1
L="$(dirname "$0")/../_logs/banco.lock"
# solo procesos python.exe que producen de verdad (no los bash que envuelven un bucle de producir)
producir_vivo() {
  powershell -NoProfile -Command "@(Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { \$_.CommandLine -like '*fab.py*producir*' }).Count" 2>/dev/null | tr -d '\r'
}
for N in ${@:-1 2}; do
  until mkdir "$L" 2>/dev/null; do sleep 15; done
  echo "agente gl-gst (golandia 1009 Buffalo/GoFr/Goravel) - corrida $N: espero a que acabe un fab producir vivo - $(date '+%Y-%m-%d %H:%M:%S')" > "$L/quien.txt"
  echo "candado tomado corrida $N $(date +%T); producir vivos: $(producir_vivo)"
  until [ "$(producir_vivo)" = "0" ]; do sleep 15; done
  sleep 10
  until [ "$(producir_vivo)" = "0" ]; do sleep 15; done
  echo "agente gl-gst (golandia 1009 Buffalo/GoFr/Goravel) - midiendo corrida $N - $(date '+%Y-%m-%d %H:%M:%S')" > "$L/quien.txt"
  echo "midiendo corrida $N $(date +%T)"
  bash ejecutar.sh $N
  rm -rf "$L"
  echo "candado suelto corrida $N $(date +%T)"
  sleep 60
done
echo FIN
