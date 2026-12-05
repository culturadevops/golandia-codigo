# oh-my-posh (Go) y Starship (Rust), binarios oficiales de sus versiones en GitHub, en la MISMA imagen.
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git bash time hyperfine strace jq \
 && rm -rf /var/lib/apt/lists/*
RUN curl -fsSL -o /usr/local/bin/oh-my-posh https://github.com/JanDeDobbeleer/oh-my-posh/releases/download/v33.4.2/posh-linux-amd64 \
 && chmod +x /usr/local/bin/oh-my-posh \
 && curl -fsSL -o /tmp/s.tgz https://github.com/starship/starship/releases/download/v1.27.0/starship-x86_64-unknown-linux-gnu.tar.gz \
 && tar xzf /tmp/s.tgz -C /usr/local/bin starship && rm /tmp/s.tgz
RUN git config --global user.email banco@ejemplo.invalid && git config --global user.name banco \
 && git config --global init.defaultBranch main && git config --global --add safe.directory '*'
COPY cfg /cfg
COPY medir.sh /medir.sh
