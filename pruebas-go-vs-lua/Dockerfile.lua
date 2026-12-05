FROM openresty/openresty:1.31.9.1-alpine
COPY src /app
RUN chmod +x /app/arrancar.sh && (openresty -v 2>&1; /usr/local/openresty/luajit/bin/luajit -v) | tr '\n' ' ' > /versiones.txt
EXPOSE 8080
ENTRYPOINT ["/app/arrancar.sh"]
