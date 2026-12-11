# gl-pyl-pydemos-<jit|ft>:1 — las mismas demos sobre los CPython 3.15.3 compilados aquí (cpython/Dockerfile).
ARG BASE
FROM ${BASE}
WORKDIR /d
COPY trabajo.py dis_demo.py tamanos.py cpu.py hilos.py ./
