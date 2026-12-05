# La imagen buena de Go: se compila en una etapa y solo el binario pasa a una imagen vacía (scratch).
# En el curso la etapa de compilación es gl-crg-constructor:1; en tu proyecto, golang:1.27.4 hace lo mismo.
FROM gl-crg-constructor:1 AS construccion
LABEL gl-crg.etapa=construccion
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /corto .

FROM scratch
COPY --from=construccion /corto /corto
USER 65534:65534
EXPOSE 8080
ENTRYPOINT ["/corto"]
CMD ["servir"]
