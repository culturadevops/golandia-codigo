# -*- coding: utf-8 -*-
"""Parte 4 · lección 2: la imagen ingenua contra la imagen desde scratch, en Go y en Rust."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from comun import Leccion  # noqa: E402

PROY = Path(__file__).resolve().parents[1] / "proyecto"
IMAGENES = {"ingenua Go": ("gl-crg-ingenua-go:1", "go", "Dockerfile.ingenua"),
            "ingenua Rust": ("gl-crg-ingenua-rs:1", "rust", "Dockerfile.ingenua"),
            "scratch Go": ("gl-crg-corto-go:1", "go", "Dockerfile"),
            "scratch Rust": ("gl-crg-corto-rs:1", "rust", "Dockerfile")}


def main(w):
    L = Leccion(w)
    for nombre, (etiqueta, carpeta, df) in IMAGENES.items():
        w(f"# {nombre}")
        L.construir(etiqueta, PROY / carpeta, df)
    w("# los tamaños: DISK USAGE es lo que ocupa en el disco; CONTENT SIZE, lo que se baja del registro (comprimido)")
    L.sh(["docker", "images", "--filter", "reference=gl-crg-ingenua-*", "--filter", "reference=gl-crg-corto-*"],
         mostrar='docker images --filter "reference=gl-crg-ingenua-*" --filter "reference=gl-crg-corto-*"')
    w("# qué hay dentro de la imagen buena")
    L.sh(["docker", "history", "--format", "{{.Size}}\t{{.CreatedBy}}", "gl-crg-corto-rs:1"],
         mostrar='docker history --format "{{.Size}}\t{{.CreatedBy}}" gl-crg-corto-rs:1')
    L.sh(["docker", "run", "--rm", "gl-crg-corto-go:1", "--help"], mostrar="docker run --rm gl-crg-corto-go:1 --help")
    L.sh(["docker", "run", "--rm", "--entrypoint", "sh", "gl-crg-corto-rs:1"],
         mostrar="docker run --rm --entrypoint sh gl-crg-corto-rs:1", check=False)
    L.sh(["docker", "image", "inspect", "-f", "{{.Config.User}}", "gl-crg-corto-rs:1"],
         mostrar='docker image inspect -f "{{.Config.User}}" gl-crg-corto-rs:1')
    w("# las ingenuas ya se midieron: se borran por su nombre")
    L.sh(["docker", "rmi", "gl-crg-ingenua-go:1", "gl-crg-ingenua-rs:1"], ver=False)
    return 0
