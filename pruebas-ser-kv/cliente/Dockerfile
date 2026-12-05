# El mismo cliente Go (kvbanco) para etcd y TiKV: clientes oficiales de cada uno (go.etcd.io/etcd/client/v3 y
# github.com/tikv/client-go/v2/rawkv, la misma versión que usa TiDB v8.5.8). Las versiones exactas quedan en go.mod.
FROM golang:1.26 AS b
ENV GOTOOLCHAIN=local CGO_ENABLED=0
WORKDIR /src
COPY main.go .
RUN go mod init kvbanco && go get go.etcd.io/etcd/client/v3@v3.7.4 github.com/tikv/client-go/v2@v2.0.8-0.20260803075849-c3b50791b9fb && go mod tidy \
 && go build -trimpath -o /kvbanco . && grep -E "etcd/client/v3 |tikv/client-go/v2 " go.mod
FROM debian:trixie-slim
COPY --from=b /kvbanco /kvbanco
COPY --from=b /src/go.mod /go.mod
ENTRYPOINT ["/kvbanco"]
