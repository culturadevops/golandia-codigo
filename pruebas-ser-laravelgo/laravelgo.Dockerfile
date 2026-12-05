# gl-ser-lg-laravelgo — la app de crear.sh (copiada en app-laravelgo/), compilada como dice la guía de despliegue:
# npm run build + go build -o app . ; en el servidor van el binario, public/ y storage/ (y el .env).
FROM gl-ser-lg-constructor:1 AS b
WORKDIR /src
COPY . .
RUN npm ci --no-audit --no-fund && npm run build && go build -o app .
FROM debian:trixie-slim
WORKDIR /srv
COPY --from=b /src/app /srv/app
COPY --from=b /src/public /srv/public
COPY --from=b /src/storage /srv/storage
COPY --from=b /src/.env /srv/.env
ENV APP_URL=http://gl-ser-lg-laravelgo:8000 APP_ENV=production APP_DEBUG=false SERVER_HOST=0.0.0.0 SERVER_PORT=8000 DB_MAX_CONNECTIONS=16 LOG_LEVEL=error
EXPOSE 8000
CMD ["/srv/app"]
