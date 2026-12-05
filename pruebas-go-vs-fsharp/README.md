# ¿Go o F#? Lo medí: el rival más parejo de Go, con .NET 11 y Native AOT (2026)

Código del vídeo [«¿Go o F#? Lo medí: el rival más parejo de Go, con .NET 11 y Native AOT (2026)»](https://youtu.be/U0B0BFYGmM8) del canal Golandia. El banco común está en `../banco-go-o-x/` (`pruebas_go_vs_x_2026_12_02.py`, `extra_ser_2026_12_02.py`, `demos_ser_2026_12_02.py`).

# Banco de «¿Go o F#?» (golandia 1014)

El mismo contrato de toda la serie «¿Go o X? Lo medí» (/suma y /trabajo, mismo resultado que el servidor de Go de
`../pruebas-go-java-revancha/go`). F# (FSharp.Core 11.0.101) con .NET 11 (SDK 11.0.100) y la API mínima de ASP.NET Core 11.0.0.

| archivo | qué es |
|---|---|
| `src/Program.fs`, `src/Servidor.fsproj` | el servidor; por defecto `Dictionary` + `ResizeArray.Sort`; `MAPA=fsharp` usa `Map` inmutable + `List.sortWith` (solo extra) |
| `Dockerfile.fsharp` | `dotnet publish` (JIT) sobre `aspnet:11.0` |
| `Dockerfile.fsharp-aot` | Native AOT (`-p:PublishAot=true`, con clang) sobre `runtime-deps:11.0` |
| `SALIDA-corrida-1.md`, `SALIDA-corrida-2.md` | el banco, dos veces (la 1 es la que sale en pantalla); variantes JIT, JIT con `DOTNET_gcServer=0` y Native AOT |
| `SALIDA-extra-1.md`, `SALIDA-extra-2.md` | `Dictionary` contra `Map` de F#, con JIT y con Native AOT |
| `SALIDA-aot-printf.md` | `eprintfn` tumba el binario de Native AOT al arrancar (por eso el servidor escribe con `stderr.WriteLine`) |

Nota: las corridas 1 y 2 se midieron antes de añadir `MAPA` (el camino por defecto pasó a devolver un array; mismo trabajo); las
extra reconstruyen las imágenes. Todo en Docker con el prefijo `gl-ser-1014-` (red 10.99.14.0/24, puerto 10014).
