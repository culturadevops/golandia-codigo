# gl-lpg-go — la app de crear-go.sh (app-go/), compilada como dice la guía de despliegue de Laravel Go:
# npm run build + go build -o app . ; en el servidor van el binario, public/ y storage/ (y el .env).
# (El mismo Dockerfile de golandia 1087, con el host de Postgres de este banco.)
FROM gl-lpg-constructor-go:1 AS b
WORKDIR /src
COPY . .
RUN npm ci --no-audit --no-fund && npm run build && go build -o app . \
 && go version -m app | awk '/^app:/{print $2} $2=="go.laravel.com"{print $2, $3}' | paste -sd' ' > version.txt
FROM debian:trixie-slim
WORKDIR /srv
COPY --from=b /src/app /srv/app
COPY --from=b /src/public /srv/public
COPY --from=b /src/storage /srv/storage
COPY --from=b /src/.env /srv/.env
# el binario no tiene --version: version.txt = versión de Go y de go.laravel.com leídas del binario (go version -m)
COPY --from=b /src/version.txt /srv/version.txt
ENV APP_URL=http://gl-lpg-go:8000 DATABASE_URL=postgres://app:app@gl-lpg-pg/tienda_go APP_ENV=production APP_DEBUG=false \
    SERVER_HOST=0.0.0.0 SERVER_PORT=8000 DB_MAX_CONNECTIONS=16 LOG_LEVEL=error
EXPOSE 8000
CMD ["/srv/app"]
