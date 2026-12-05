# GORM v1.31.2 + gorm.io/driver/postgres v1.6.3 (pgx v5). Se cronometra la compilación en limpio (sin caché).
FROM golang:1.25 AS b
ENV GOTOOLCHAIN=local CGO_ENABLED=0
WORKDIR /src
COPY main.go .
RUN go mod init banco-gorm && go get gorm.io/gorm@v1.31.2 gorm.io/driver/postgres@v1.6.3 && go mod tidy && go mod download
RUN /bin/bash -c 'go clean -cache; set -e; s=$(date +%s%N); go build -trimpath -o /banco .; e=$(date +%s%N); echo "COMPILAR_MS $(( (e - s) / 1000000 ))" | tee /compilar.txt' && go version >> /compilar.txt
FROM debian:trixie-slim
COPY --from=b /banco /banco
COPY --from=b /compilar.txt /compilar.txt
COPY --from=b /src/go.mod /go.mod
ENTRYPOINT ["/banco"]
