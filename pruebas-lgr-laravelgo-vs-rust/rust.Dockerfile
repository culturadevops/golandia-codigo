# gl-lgr-rust — la app de crear.sh (app-rust/), compilada como dice la guía de despliegue de Laravel Rust:
# npm run build + cargo build --release; en el servidor van el binario, public/, resources/views/ y storage/ (y el .env).
FROM gl-lgr-constructor:1 AS b
WORKDIR /src
COPY . .
RUN npm ci --no-audit --no-fund && npm run build && cargo build --release
FROM debian:trixie-slim
WORKDIR /srv
COPY --from=b /src/target/release/tienda /srv/app
COPY --from=b /src/public /srv/public
COPY --from=b /src/resources/views /srv/resources/views
COPY --from=b /src/storage /srv/storage
COPY --from=b /src/.env /srv/.env
ENV APP_URL=http://gl-lgr-rust:8000 DATABASE_URL=postgres://app:app@gl-lgr-pg/tienda_rs APP_ENV=production APP_DEBUG=false \
    SERVER_HOST=0.0.0.0 SERVER_PORT=8000 DB_MAX_CONNECTIONS=16 LOG_LEVEL=error
EXPOSE 8000
CMD ["/srv/app"]
