FROM golang:1.26 AS b
ENV GOTOOLCHAIN=local CGO_ENABLED=0
WORKDIR /src
COPY main.go .
RUN go mod init carga && go build -trimpath -o /carga .
FROM debian:trixie-slim
COPY --from=b /carga /carga
ENTRYPOINT ["/carga"]
