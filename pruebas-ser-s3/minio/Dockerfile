# MinIO (Go) desde su código: la edición comunitaria ya no publica binarios ni imágenes (dl.min.io da 410; el README dice
# «Source-Only Distribution»; el repo está archivado). Se compila la ÚLTIMA release, RELEASE.2025-10-15T17-29-55Z, con las
# mismas ldflags que su Makefile (buildscripts/gen-ldflags.go), estática, y se deja sola en una imagen FROM scratch, como Garage.
FROM golang:1.25 AS b
ENV GOTOOLCHAIN=local CGO_ENABLED=0
RUN git clone --depth 1 -b RELEASE.2025-10-15T17-29-55Z https://github.com/minio/minio /src
WORKDIR /src
RUN go build -tags kqueue -trimpath --ldflags "$(go run buildscripts/gen-ldflags.go)" -o /minio . && /minio --version
FROM scratch
COPY --from=b /minio /minio
ENTRYPOINT ["/minio"]
