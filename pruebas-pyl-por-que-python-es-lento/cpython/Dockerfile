# gl-pyl-cpython-<variante>:1 — CPython 3.15.3 compilado desde el tarball de python.org con LAS MISMAS opciones que la imagen
# oficial python:3.15.3-slim-trixie (--enable-optimizations --with-lto --enable-shared) MÁS la de la variante:
#   VARIANTE=jit  → --enable-experimental-jit=yes-off  (JIT compilado, apagado por defecto; PYTHON_JIT=1 lo enciende)
#   VARIANTE=ft   → --disable-gil                       (free-threaded; PYTHON_GIL=1 vuelve a poner el GIL)
# El JIT de 3.15 necesita LLVM 21 y un python3 SOLO para compilar CPython (apt.llvm.org; Tools/jit/build.py); la imagen final no los lleva.
FROM debian:trixie-slim AS b
ARG OPCION
RUN apt-get update && apt-get install -y --no-install-recommends build-essential wget ca-certificates gnupg pkg-config python3 \
      libssl-dev zlib1g-dev libbz2-dev libffi-dev liblzma-dev libsqlite3-dev libreadline-dev uuid-dev libzstd-dev \
 && wget -qO /etc/apt/trusted.gpg.d/apt.llvm.org.asc https://apt.llvm.org/llvm-snapshot.gpg.key \
 && echo "deb http://apt.llvm.org/trixie/ llvm-toolchain-trixie-21 main" > /etc/apt/sources.list.d/llvm.list \
 && apt-get update && apt-get install -y --no-install-recommends clang-21 llvm-21 lld-21
WORKDIR /src
RUN wget -q https://www.python.org/ftp/python/3.15.3/Python-3.15.3.tar.xz && sha256sum Python-3.15.3.tar.xz > /sha256.txt \
 && tar xf Python-3.15.3.tar.xz
WORKDIR /src/Python-3.15.3
RUN ./configure --prefix=/opt/py --enable-optimizations --with-lto --enable-shared --with-ensurepip \
      LDFLAGS="-Wl,-rpath,/opt/py/lib" $OPCION > /configure.log 2>&1 || (tail -40 /configure.log; exit 1) \
 && (make -j12 > /make.log 2>&1 || (tail -60 /make.log; grep -n -i -E "error|llvm|clang" /configure.log | tail -20; exit 1)) && make install > /install.log 2>&1 \
 && cp /sha256.txt /opt/py/FUENTE-sha256.txt && echo "$OPCION" > /opt/py/OPCION.txt
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends libssl3t64 zlib1g libbz2-1.0 libffi8 liblzma5 libsqlite3-0 \
      libreadline8t64 libuuid1 libzstd1 ca-certificates && rm -rf /var/lib/apt/lists/*
COPY --from=b /opt/py /opt/py
ENV PATH=/opt/py/bin:$PATH
RUN ln -s /opt/py/bin/python3.15* /usr/local/bin/ 2>/dev/null; python3 -VV
