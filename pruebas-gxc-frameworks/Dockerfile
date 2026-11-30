# Los cinco servidores salen del MISMO paso de compilación (golang:1.27.4, CGO_ENABLED=0, -trimpath) y cada imagen final
# es FROM scratch con un solo binario. ARG SRV elige cuál.
FROM golang:1.27.4 AS build
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN mkdir /out && for s in nethttp gin echo fiber chi; do \
      CGO_ENABLED=0 go build -trimpath -o /out/$s ./cmd/$s && \
      CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /out/$s-sw ./cmd/$s || exit 1; done
FROM scratch AS final
ARG SRV
COPY --from=build /out/${SRV} /srv
EXPOSE 8080
ENTRYPOINT ["/srv"]
