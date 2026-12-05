# worker_processes auto con --cpus 2 (golandia 1012, 2026-12-02)

```
$ docker run -d --rm --ulimit core=1 --name gl-ser-1012-cuenta -e WORKERS=auto --cpus 2 --memory 1g gl-ser-1012-lua:1
$ docker exec gl-ser-1012-cuenta sh -c "ps -o args | sort | uniq -c"
      1 {openresty} nginx: master process openresty -c /app/nginx.conf -g daemon off; worker_processes auto;
     24 {openresty} nginx: worker process
$ docker exec gl-ser-1012-cuenta nproc
24
```

`--cpus 2` limita el TIEMPO de CPU (cuota de cgroup), no el número de núcleos visibles: nginx cuenta 24 y arranca 24 procesos.
