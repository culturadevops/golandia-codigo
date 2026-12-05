# La imagen buena de Rust: se compila para musl (binario estático) y solo el binario pasa a scratch.
# En el curso la etapa de compilación es gl-crg-constructor:1, que ya trae el target musl; en tu proyecto:
# rust:1.99.1 + rustup target add x86_64-unknown-linux-musl.
FROM gl-crg-constructor:1 AS construccion
LABEL gl-crg.etapa=construccion
WORKDIR /src
COPY Cargo.toml Cargo.lock ./
COPY src ./src
RUN cargo build --release --target x86_64-unknown-linux-musl \
 && cp target/x86_64-unknown-linux-musl/release/corto /corto

FROM scratch
COPY --from=construccion /corto /corto
USER 65534:65534
EXPOSE 8080
ENTRYPOINT ["/corto"]
CMD ["servir"]
