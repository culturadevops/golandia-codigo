# mistral.rs v0.9.5 (Rust): el binario OFICIAL de CPU de su release en GitHub (mistralrs-cpu-x86_64-unknown-linux-gnu.tar.gz),
# sin tocar, en debian:trixie-slim. Ollama usa su imagen oficial (ollama/ollama:0.40.19).
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates libssl3 && rm -rf /var/lib/apt/lists/*
COPY mistralrs-cpu.tar.gz /tmp/m.tgz
RUN tar xzf /tmp/m.tgz -C /usr/local/bin && rm /tmp/m.tgz && mistralrs --version
ENTRYPOINT ["mistralrs"]
