# Imagen de producción del inventario: se compila en una etapa y se copia lo que dice la guía de
# despliegue (el binario, public/ y storage/). Sin .env: la configuración entra por variables.
FROM golang:1.27.4 AS compilar
COPY --from=node:24-trixie /usr/local/bin/ /usr/local/bin/
COPY --from=node:24-trixie /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN npm run build && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o app .

FROM debian:trixie-slim
RUN useradd --system --uid 10001 inventario
WORKDIR /srv
COPY --from=compilar /src/app ./app
COPY --from=compilar /src/public ./public
COPY --from=compilar --chown=inventario /src/storage ./storage
USER inventario
ENV APP_ENV=production APP_DEBUG=false SERVER_HOST=0.0.0.0 SERVER_PORT=8000 LOG_CHANNEL=stderr
EXPOSE 8000
CMD ["./app"]
