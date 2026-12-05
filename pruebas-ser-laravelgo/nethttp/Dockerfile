FROM golang:1.27 AS b
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY main.go .
RUN CGO_ENABLED=0 go build -o /app .
FROM debian:trixie-slim
COPY --from=b /app /app
ENV DATABASE_URL=postgres://app:app@gl-ser-lg-pg/tareas
EXPOSE 8000
CMD ["/app"]
