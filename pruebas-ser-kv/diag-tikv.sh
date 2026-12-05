# diag-tikv.sh MEM — golandia 1019: TiKV v8.5.8 de fábrica con --memory MEM (1g, 2g…). ¿Se muere (OOM) al cargar 100.000 claves? Desde Git Bash.
export MSYS_NO_PATHCONV=1
docker network create --subnet 10.90.19.0/24 gl-ser-kv >/dev/null 2>&1
docker run -d --name gl-ser-kv-pd --network gl-ser-kv --cpus 1 --memory 512m --ulimit nofile=1048576:1048576 pingcap/pd:v8.5.8 --name=pd1 --data-dir=/data --client-urls=http://0.0.0.0:2379 --advertise-client-urls=http://gl-ser-kv-pd:2379 --peer-urls=http://0.0.0.0:2380 --advertise-peer-urls=http://gl-ser-kv-pd:2380 --initial-cluster=pd1=http://gl-ser-kv-pd:2380 >/dev/null
docker run -d --name gl-ser-kv-tikv --network gl-ser-kv --cpus 2 --memory ${1:-1g} --ulimit nofile=1048576:1048576 pingcap/tikv:v8.5.8 --addr=0.0.0.0:20160 --advertise-addr=gl-ser-kv-tikv:20160 --data-dir=/data --pd=gl-ser-kv-pd:2379 >/dev/null
sleep 15
echo "--- reposo"; docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' gl-ser-kv-tikv
docker logs gl-ser-kv-tikv 2>&1 | grep -iE "memory|block.cache|capacity|quota|limit" | head -12 | cut -c1-260
echo "--- carga 100000"
timeout 300 docker run --rm --name gl-ser-kv-cli --network gl-ser-kv gl-ser-kv-cliente:1 -db tikv -ep gl-ser-kv-pd:2379 -fase carga -n 100000 2>&1 | grep -E "^RES|ERROR" | cut -c1-300
docker inspect -f 'OOMKilled={{.State.OOMKilled}} Status={{.State.Status}} ExitCode={{.State.ExitCode}}' gl-ser-kv-tikv
docker stats --no-stream --format '{{.Name}} {{.MemUsage}}' gl-ser-kv-tikv
docker rm -f gl-ser-kv-tikv gl-ser-kv-pd >/dev/null 2>&1
