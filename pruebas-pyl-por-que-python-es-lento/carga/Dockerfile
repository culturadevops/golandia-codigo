# gl-pyl-carga — el cliente de carga (Go, sin dependencias). Corre en su propio contenedor, en otras CPU.
FROM golang:1.27.5 AS b
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 go build -o /carga .
FROM debian:trixie-slim
COPY --from=b /carga /carga
ENTRYPOINT ["/carga"]
