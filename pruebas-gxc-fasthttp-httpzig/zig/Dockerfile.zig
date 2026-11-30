# Imagen para compilar Zig: el tarball oficial de ziglang.org, versión fija (0.17.1, 2026-11-02) y suma comprobada
# (la de https://ziglang.org/download/index.json).
FROM debian:trixie-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl xz-utils ca-certificates git && rm -rf /var/lib/apt/lists/* \
 && curl -sSL https://ziglang.org/download/0.17.1/zig-x86_64-linux-0.17.1.tar.xz -o /tmp/zig.tar.xz \
 && echo "3581863e3cbcfd0fce0efc682ce7e9e93da96668a977791d356a26d2a7e9b17a  /tmp/zig.tar.xz" | sha256sum -c - \
 && tar -xJf /tmp/zig.tar.xz -C /opt && mv /opt/zig-x86_64-linux-0.17.1 /opt/zig && rm /tmp/zig.tar.xz
ENV PATH="/opt/zig:${PATH}"
