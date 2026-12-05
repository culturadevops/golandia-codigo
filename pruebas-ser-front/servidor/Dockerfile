# El backend Go de golandia 1024 (net/http + datastar-go v1.2.2) con las tres páginas y las tres librerías.
# Se construye desde recursos/pruebas-ser-front: docker build -f servidor/Dockerfile -t gl-ser-front-srv:1 .
FROM golang:1.26 AS b
ENV GOTOOLCHAIN=local CGO_ENABLED=0
WORKDIR /src
COPY servidor/main.go .
RUN go mod init frontbanco && go get github.com/starfederation/datastar-go@v1.2.2 && go mod tidy \
 && go build -trimpath -o /srv-front . && grep -E "datastar-go |^go " go.mod
FROM debian:trixie-slim
COPY --from=b /srv-front /srv-front
COPY --from=b /src/go.mod /go.mod
COPY estatico /srv/estatico
EXPOSE 8080
ENTRYPOINT ["/srv-front"]
