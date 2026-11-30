FROM alpine:3.24.3
RUN apk add --no-cache wrk
COPY post.lua /post.lua
ENTRYPOINT ["wrk"]
