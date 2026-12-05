# SeaORM 2.0.4 sobre sqlx-postgres, tokio. Se cronometra `cargo build --release` en limpio (dependencias ya descargadas).
FROM rust:1-trixie AS b
WORKDIR /src
COPY Cargo.toml .
COPY src src
RUN cargo fetch
RUN /bin/bash -c 'set -e; s=$(date +%s%N); cargo build --release --offline; e=$(date +%s%N); echo "COMPILAR_MS $(( (e - s) / 1000000 ))" | tee /compilar.txt' && rustc --version >> /compilar.txt
FROM debian:trixie-slim
COPY --from=b /src/target/release/banco-seaorm /banco
COPY --from=b /compilar.txt /compilar.txt
COPY --from=b /src/Cargo.lock /Cargo.lock
ENTRYPOINT ["/banco"]
