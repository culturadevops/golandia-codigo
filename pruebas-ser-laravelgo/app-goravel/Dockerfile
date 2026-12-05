FROM golang:1.27 AS b
WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN sed -i "s/^APP_KEY=.*/APP_KEY=$(head -c 48 /dev/urandom | base64 | tr -dc A-Za-z0-9 | head -c 32)/" .env && grep -Eq "^APP_KEY=[A-Za-z0-9]{32}$" .env && CGO_ENABLED=0 go build -o /out/app . && cp .env /out/.env && cp -r public resources /out/ && ls /out
FROM debian:trixie-slim
WORKDIR /srv
COPY --from=b /out/ /srv/
EXPOSE 8000
CMD ["/srv/app"]
