# Diagnóstico del 1006: cuota de CPU y Connection: close

> 2026-11-29 19:47, con el candado. GET /usuarios/42, c=64, 10 s, wrk -t6 (6 CPU). «frenadas» = nr_throttled del cgroup del servidor durante la carga (periodos de 100 ms en que la cuota lo paró).

## 1 · --cpus 2 (cuota) contra --cpuset-cpus 2,3 (dos núcleos, sin cuota)

| variante | límite | pet/s | p50 ms | p99 ms | CPU media % | frenadas | hilos |
|---|---|---:|---:|---:|---:|---:|---:|
| fasthttp | --cpus 2 | 373758 | 0.14 | 0.68 | 199.0 | 25 | 5 |
| fasthttp | --cpuset-cpus 2,3 | 308119 | 0.16 | 4.18 | 163.3 | 0 | 6 |
| httpz | --cpus 2 | 95296 | 0.29 | 59.77 | 200.2 | 98 | 34 |
| httpz | --cpuset-cpus 2,3 | 385274 | 0.12 | 1.21 | 192.9 | 0 | 34 |
| httpz-1w2h | --cpus 2 | 408647 | 0.10 | 21.90 | 198.9 | 98 | 4 |
| httpz-1w2h | --cpuset-cpus 2,3 | 310467 | 0.17 | 1.38 | 152.2 | 0 | 4 |
| nethttp | --cpus 2 | 212605 | 0.25 | 1.53 | 196.4 | 12 | 7 |
| nethttp | --cpuset-cpus 2,3 | 203943 | 0.26 | 1.98 | 187.8 | 0 | 6 |

## 2 · Cabeceras de la respuesta a una petición con Connection: close (curl -v)

### fasthttp
```
< HTTP/1.1 200 OK
< Server: fasthttp
< Date: Mon, 30 Nov 2026 00:49:28 GMT
< Content-Type: application/json
< Content-Length: 73
< Connection: close
< 
* shutting down connection #0
```
### httpz
```
< HTTP/1.1 200 
< Content-Type: application/json; charset=UTF-8
< Content-Length: 73
< 
* Connection #0 to host 10.96.0.20:8080 left intact
```
### httpz-1w2h
```
< HTTP/1.1 200 
< Content-Type: application/json; charset=UTF-8
< Content-Length: 73
< 
* Connection #0 to host 10.96.0.20:8080 left intact
```
### nethttp
```
< HTTP/1.1 200 OK
< Content-Type: application/json
< Date: Mon, 30 Nov 2026 00:49:33 GMT
< Content-Length: 73
< Connection: close
< 
* shutting down connection #0
```

> Terminó 2026-11-29 19:49.

## 3 · cpu.stat del contenedor, antes y después de 5 s de carga (httpz-1w2h, --cpus 2, c=64)

> 2026-11-29 20:08, con el candado. `cat /sys/fs/cgroup/cpu.stat` del cgroup del servidor (leído desde un busybox, la imagen es FROM scratch). wrk: 380959 pet/s, p99 17.47 ms.

### antes
```
usage_usec 20912
user_usec 8364
system_usec 12547
nice_usec 0
nr_periods 3
nr_throttled 0
throttled_usec 0
nr_bursts 0
burst_usec 0
```
### después
```
usage_usec 10157596
user_usec 1551081
system_usec 8606514
nice_usec 0
nr_periods 56
nr_throttled 50
throttled_usec 1517306
nr_bursts 0
burst_usec 0
```
