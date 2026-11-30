# -*- coding: utf-8 -*-
"""pruebas_gxc_http.py — lo común de los dos bancos HTTP gl-gxc (golandia, 2026-11-28):
  · pruebas_gxc_frameworks.py  («¿Gin, Echo, Fiber o Chi? El mismo API en los cuatro, medido», + net/http)
  · pruebas_gxc_fasthttp_httpzig.py  («fasthttp contra http.zig»)

Banco: red gl-gxc-red (10.96.0.0/24). El servidor en 10.96.0.20 con --cpus 2 --memory 1g (contenedor gl-gxc-srv, NUNCA
«srv», que es el nombre de otros bancos); el cliente wrk (Alpine 3.24.3, 6 hilos) en otro contenedor con --cpus 6; curl
(curlimages/curl:8.17.0) para las comprobaciones. Muestreo del cgroup del servidor cada 0,5 s (muestreo.py, con el
auxiliar renombrado gl-gxc-muestreo-…).
"""
import json
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pruebas_gxc_comun as K  # noqa: E402
import muestreo as MU  # noqa: E402

RED, SUBRED = f"{K.P}-red", "10.96.0.0/24"
IP_S = "10.96.0.20"
SRV = f"{K.P}-srv"
WRK_IMG = f"{K.P}-wrk:1"
CURL_IMG = "curlimages/curl:8.17.0"


class Muestreo(MU.Muestreo):
    """El de la serie, con el contenedor auxiliar llamado gl-gxc-muestreo-… (regla del prefijo) y --ulimit core=1."""

    def iniciar(self):
        r = subprocess.run(["docker", "inspect", "-f", "{{.Id}}", self.contenedor], capture_output=True, text=True)
        cid = r.stdout.strip()
        if r.returncode != 0 or not cid:
            raise RuntimeError(f"muestreo: no existe el contenedor {self.contenedor!r}")
        self._nombre = f"{K.P}-muestreo-{int(time.time() * 1000) % 100000}"
        args = ["docker", "run", "--rm", "--ulimit", "core=1", "--name", self._nombre, "--cgroupns=host", "--cpus", "0.25",
                "-v", "/sys/fs/cgroup:/cg:ro", MU.IMAGEN, "sh", "-c", MU._BUCLE, "muestreo", cid, str(self.intervalo), ""]
        self._proc = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1,
                                      env=MU._sin_conversion_de_rutas())
        self._hilo = threading.Thread(target=self._leer, daemon=True)
        self._hilo.start()
        fin = time.perf_counter() + 15
        while not self.crudo and time.perf_counter() < fin and self._proc.poll() is None:
            time.sleep(0.02)
        if not self.crudo:
            raise RuntimeError(f"muestreo sin muestras ({self.errores[:3]})")
        return self


def red():
    K.rm(SRV)
    K.sh(["docker", "network", "rm", RED], timeout=60)
    K.sh(["docker", "network", "create", "--subnet", SUBRED, RED], timeout=60, check=True)


def quitar_red():
    K.rm(SRV)
    K.sh(["docker", "network", "rm", RED], timeout=60)


def curl_lote(peticiones):
    """[(método, ruta, cuerpo|None)] → [(código, cabecera X-Banco, cuerpo)] con UN contenedor de curl para todas."""
    partes = []
    for i, (m, ruta, cuerpo) in enumerate(peticiones):
        datos = f"-H 'Content-Type: application/json' --data-raw '{cuerpo}'" if cuerpo is not None else ""
        partes.append(f"echo '__INI__{i}'; curl -s -i -X {m} {datos} 'http://{IP_S}:8080{ruta}'; echo; echo '__FIN__'")
    r = subprocess.run(["docker", "run", "--rm", "--ulimit", "core=1", "--name", f"{K.P}-curl", "--network", RED,
                        "--entrypoint", "sh", CURL_IMG, "-c", "; ".join(partes)],
                       capture_output=True, timeout=120, env=MU._sin_conversion_de_rutas())
    t = r.stdout.decode("utf-8", errors="replace")
    res = []
    for i in range(len(peticiones)):
        trozo = t.split(f"__INI__{i}\n", 1)[1].split("\n__FIN__", 1)[0]
        cab, _, cuerpo = trozo.replace("\r\n", "\n").partition("\n\n")
        m = re.match(r"HTTP/[\d.]+ (\d+)", cab)
        xb = re.search(r"(?im)^x-banco:\s*(\S+)", cab)
        res.append((int(m.group(1)) if m else -1, xb.group(1) if xb else None, cuerpo.strip(), cab))
    return res


def contador():
    (c, _, b, _), = curl_lote([("GET", "/contador", None)])
    if c != 200:
        raise SystemExit(f"⛔ /contador respondió {c}: {b[:200]}")
    return json.loads(b)["peticiones"]


def arrancar(imagen, env=None, extra=None):
    K.rm(SRV)
    a = ["docker", "run", "-d", "--name", SRV, "--network", RED, "--ip", IP_S, "--cpus", "2", "--memory", "1g",
         "--memory-swap", "1g"]
    for k, v in (env or {}).items():
        a += ["-e", f"{k}={v}"]
    K.sh(a + (extra or []) + [imagen], timeout=120, check=True)
    t0 = time.time()
    while time.time() - t0 < 30:
        r = subprocess.run(["docker", "run", "--rm", "--ulimit", "core=1", "--name", f"{K.P}-curl", "--network", RED, CURL_IMG,
                            "-s", "-o", "/dev/null", "-w", "%{http_code}", f"http://{IP_S}:8080/contador"],
                           capture_output=True, text=True, timeout=60, env=MU._sin_conversion_de_rutas())
        if r.stdout.strip() == "200":
            return time.time() - t0
        time.sleep(0.3)
    logs = K.sh(["docker", "logs", SRV]).stdout[-1500:]
    raise SystemExit(f"⛔ {imagen} no respondió 200 en 30 s\n{logs}")


def _ms(v, u):
    return float(v) * {"us": 0.001, "ms": 1.0, "s": 1000.0}[u]


def wrk(ruta, c, seg, script=None, cerrar=False, hilos=6):
    a = ["docker", "run", "--name", f"{K.P}-wrk", "--network", RED, "--cpus", "6", WRK_IMG, "-t", str(min(hilos, c)),
         "-c", str(c), "-d", f"{seg}s", "--timeout", "10s", "--latency"]
    if script:
        a += ["-s", script]
    if cerrar:
        a += ["-H", "Connection: close"]
    r = K.sh(a + [f"http://{IP_S}:8080{ruta}"], timeout=seg + 120, env=MU._sin_conversion_de_rutas())
    t = r.stdout + r.stderr
    rps = re.search(r"Requests/sec:\s+([\d.]+)", t)
    p50 = re.search(r"\s50%\s+([\d.]+)(us|ms|s)", t)
    p99 = re.search(r"\s99%\s+([\d.]+)(us|ms|s)", t)
    tot = re.search(r"(\d+) requests in ([\d.]+)(m|s)", t)
    no2 = re.search(r"Non-2xx or 3xx responses: (\d+)", t)
    sock = re.search(r"Socket errors: (.*)", t)
    total = int(tot.group(1)) if tot else 0
    malas = int(no2.group(1)) if no2 else 0
    return dict(rps=float(rps.group(1)) if rps else 0.0, p50=_ms(*p50.groups()) if p50 else None,
                p99=_ms(*p99.groups()) if p99 else None, total=total, ok=total - malas, no2xx=malas,
                errores=sock.group(1).strip() if sock else "", crudo=t)


def imagen_mib(img):
    return int(K.sh(["docker", "image", "inspect", img, "--format", "{{.Size}}"], check=True).stdout.strip()) / 2**20


def lineas_codigo(ruta):
    """Líneas que no están vacías ni son solo comentario (// o #)."""
    return len([l for l in Path(ruta).read_text(encoding="utf-8").splitlines()
                if l.strip() and not l.strip().startswith(("//", "#"))])
