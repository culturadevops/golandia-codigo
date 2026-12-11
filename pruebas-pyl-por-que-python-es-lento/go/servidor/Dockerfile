# gl-pyl-go:1 — el servidor de Go 1.27.5 (net/http + pgx v5, la última), `go build` normal, binario estático sobre scratch.
FROM golang:1.27.5-trixie AS b
WORKDIR /src
COPY main.go .
RUN go mod init servidor && go get github.com/jackc/pgx/v5@latest && go mod tidy \
 && CGO_ENABLED=0 go build -o /servidor . && go version -m /servidor | grep -E "go1|pgx" > /version.txt
FROM scratch
COPY --from=b /servidor /servidor
COPY --from=b /version.txt /version.txt
ENTRYPOINT ["/servidor"]
