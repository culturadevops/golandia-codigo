# gl-pyl-pydemos:1 — python:3.15.3-slim-trixie + numpy, con las demos (dis, tamaños, CPU, hilos, numpy).
FROM python:3.15.3-slim-trixie
RUN pip install --no-cache-dir --root-user-action=ignore numpy==2.5.5
WORKDIR /d
COPY trabajo.py dis_demo.py tamanos.py cpu.py hilos.py numpy_demo.py matmul.py ./
