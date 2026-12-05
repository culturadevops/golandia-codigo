# diag-tikv-mem.sh — golandia 1019: TiKV v8.5.8 vacío y en reposo, con --memory 2g, 3g y 4g. ¿La memoria que ocupa sigue al
# límite del contenedor? Para cada límite: memory-usage-limit y block-cache que elige TiKV (de su log), VmRSS / RssAnon del
# proceso (/proc/1/status) y anon / file del cgroup (memory.stat). Desde Git Bash, con el candado:
#   python investigacion/ser_candado.py "kv mem" -- "C:/Program Files/Git/bin/bash.exe" recursos/pruebas-ser-kv/diag-tikv-mem.sh
export MSYS_NO_PATHCONV=1
docker network create --subnet 10.90.19.0/24 gl-ser-kv >/dev/null 2>&1
for MEM in 2g 3g 4g; do
  docker run -d --name gl-ser-kv-pd --network gl-ser-kv --cpus 1 --memory 512m --ulimit nofile=1048576:1048576 pingcap/pd:v8.5.8 --name=pd1 --data-dir=/data --client-urls=http://0.0.0.0:2379 --advertise-client-urls=http://gl-ser-kv-pd:2379 --peer-urls=http://0.0.0.0:2380 --advertise-peer-urls=http://gl-ser-kv-pd:2380 --initial-cluster=pd1=http://gl-ser-kv-pd:2380 >/dev/null
  docker run -d --name gl-ser-kv-tikv --network gl-ser-kv --cpus 2 --memory $MEM --ulimit nofile=1048576:1048576 pingcap/tikv:v8.5.8 --addr=0.0.0.0:20160 --advertise-addr=gl-ser-kv-tikv:20160 --data-dir=/data --pd=gl-ser-kv-pd:2379 >/dev/null
  i=0; until [ $i -ge 30 ]; do i=$((i+1)); docker exec gl-ser-kv-tikv true 2>/dev/null; perl -e 'select(undef,undef,undef,1)'; done
  echo "=== --memory $MEM (30 s en reposo, sin claves)"
  docker logs gl-ser-kv-tikv 2>&1 | grep -o '"memory-usage-limit":"[^"]*"' | head -1
  docker logs gl-ser-kv-tikv 2>&1 | grep -o '"block-cache":{"capacity":"[^"]*"' | head -1
  docker exec gl-ser-kv-tikv sh -c 'grep -E "VmRSS|RssAnon|RssFile" /proc/1/status' 2>&1
  CID=$(docker inspect -f '{{.Id}}' gl-ser-kv-tikv)
  docker run --rm --name gl-ser-kv-mem --cgroupns=host -v /sys/fs/cgroup:/cg:ro busybox:1.37 sh -c "cat /cg/docker/$CID/memory.stat /cg/system.slice/docker-$CID.scope/memory.stat 2>/dev/null | grep -E '^(anon|file) '"
  docker rm -f gl-ser-kv-tikv gl-ser-kv-pd >/dev/null 2>&1
done
docker network rm gl-ser-kv >/dev/null 2>&1
