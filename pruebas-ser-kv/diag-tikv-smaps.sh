# diag-tikv-smaps.sh — golandia 1019: TiKV vacío, --memory 4g: las 6 regiones con más memoria anónima (/proc/1/smaps) y la
# configuración de memoria que elige (log «using config»). Desde Git Bash, con el candado.
export MSYS_NO_PATHCONV=1
docker network create --subnet 10.90.19.0/24 gl-ser-kv >/dev/null 2>&1
docker run -d --name gl-ser-kv-pd --network gl-ser-kv --cpus 1 --memory 512m --ulimit nofile=1048576:1048576 pingcap/pd:v8.5.8 --name=pd1 --data-dir=/data --client-urls=http://0.0.0.0:2379 --advertise-client-urls=http://gl-ser-kv-pd:2379 --peer-urls=http://0.0.0.0:2380 --advertise-peer-urls=http://gl-ser-kv-pd:2380 --initial-cluster=pd1=http://gl-ser-kv-pd:2380 >/dev/null
docker run -d --name gl-ser-kv-tikv --network gl-ser-kv --cpus 2 --memory 4g --ulimit nofile=1048576:1048576 pingcap/tikv:v8.5.8 --addr=0.0.0.0:20160 --advertise-addr=gl-ser-kv-tikv:20160 --data-dir=/data --pd=gl-ser-kv-pd:2379 >/dev/null
i=0; until [ $i -ge 30 ]; do i=$((i+1)); perl -e 'select(undef,undef,undef,1)'; done
docker exec gl-ser-kv-tikv sh -c 'awk "/^[0-9a-f]+-[0-9a-f]+ /{r=\$0} /^Anonymous:/{if(\$2>50000) print \$2\" kB  \"r}" /proc/1/smaps | sort -rn | head -6'
docker logs gl-ser-kv-tikv 2>&1 | grep "using config" | tr ',' '\n' | grep -iE 'memory-usage-limit|block-cache|capacity|memory-quota|mem-quota|in-memory|write-buffer-limit|grpc-memory' | head -20
docker rm -f gl-ser-kv-tikv gl-ser-kv-pd >/dev/null 2>&1
docker network rm gl-ser-kv >/dev/null 2>&1
