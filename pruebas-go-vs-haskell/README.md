# ¿Go o Haskell? Lo medí: el lenguaje funcional puro contra Go (2026)

Código del vídeo [«¿Go o Haskell? Lo medí: el lenguaje funcional puro contra Go (2026)»](https://youtu.be/zlJL98XtTQE) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_11_28.py`, `extra_go_vs_x_2026_11_28.py`, `demos_go_vs_x_2026_11_28.py`).

# Banco de «¿Go o Haskell?» (golandia 983)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). Haskell con GHC 9.14.1 y Warp + WAI (el servidor de facto; GHC no trae servidor HTTP).

| archivo | qué es |
|---|---|
| `src/Main.hs` | el servidor; `HashMap` de unordered-containers, `sortBy`, JSON con `Builder`; todo forzado antes de leer el reloj |
| `src/servidor.cabal`, `src/cabal.project` | `-O2 -threaded -rtsopts`; los núcleos se eligen con `GHCRTS` (`-N2`, `-N`, `-A64m`) |
| `Dockerfile.haskell` | `cabal update` + `cabal build` → debian:bookworm-slim + libgmp |
| `SALIDA-corrida-1.md`, `SALIDA-corrida-2.md` | el banco, dos veces (`SALIDA.md` = la que sale en pantalla) |
| `SALIDA-corrida-2-PARCIAL.md` | ⚠️ la primera corrida 2, cortada por un reinicio del PC: NO cuenta |
| `SALIDA-extra-1.md` | `mod` contra `rem` en /suma (`SUMA=rem`): 0,391 frente a 0,392 ms, sin diferencia |
| `SALIDA-demos.md` | núcleos que ve, capacidades, binario (sin cronómetro) |

```powershell
python investigacion\pruebas_go_vs_x_2026_11_28.py haskell 1     # con el candado _logs\banco.lock tomado
python investigacion\pruebas_go_vs_x_2026_11_28.py haskell 2
```

Todo en Docker con el prefijo `gl-gxa-983-` (contenedor `gl-gxa-983-srv`, red `gl-gxa-983-red` 10.98.3.0/24, puerto 9983).
