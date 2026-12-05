# Solo para el diagnóstico de 1020: tcpdump en la red de Postgres (--net=container:gl-ser-orm-pg).
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends tcpdump && rm -rf /var/lib/apt/lists/*
