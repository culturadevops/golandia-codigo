# http.zig (commit 78059fc, 2026-11-28) con Zig 0.17.1 oficial (gl-gxc-zig:0.17.1, ver Dockerfile.zig): binario estático
# (musl) ReleaseFast, y también ReleaseSmall para comparar tamaño; la imagen final es FROM scratch con el ReleaseFast.
FROM gl-gxc-zig:0.17.1 AS build
WORKDIR /src
COPY build.zig build.zig.zon ./
COPY src ./src
RUN zig build -Doptimize=ReleaseFast -Dtarget=x86_64-linux-musl --prefix /out/fast \
 && zig build -Doptimize=ReleaseSmall -Dtarget=x86_64-linux-musl --prefix /out/small
FROM scratch AS final
COPY --from=build /out/fast/bin/servidor /srv
EXPOSE 8080
ENTRYPOINT ["/srv"]
