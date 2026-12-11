# gl-pyl-godemos:1 — las demos de Go (Go 1.27.5): tamanos, cpu, hilos; y el ensamblador de trabajo() en /objdump.txt.
FROM golang:1.27.5-trixie AS b
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 go build -o /demos . && go tool objdump -s 'main.trabajo$' /demos > /objdump.txt
FROM debian:trixie-slim
COPY --from=b /demos /demos
COPY --from=b /objdump.txt /objdump.txt
ENTRYPOINT ["/demos"]
