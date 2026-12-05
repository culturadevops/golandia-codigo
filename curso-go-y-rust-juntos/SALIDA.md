# SALIDA — Go y Rust juntos: cgo, FFI y WebAssembly

> Generado por `ejecutar_todo.py`. **No se escribe a mano.** Los errores de compilación son a propósito:
> cada lección enseña qué dice el compilador. «codigo de salida 101» = cargo no compiló o el programa
> de Rust entró en pánico; «codigo de salida 1» de go run = no compiló o el programa terminó con error.
> Cada lección lleva la fecha en que se ejecutó por última vez.

- última ejecución: `2026-12-04 14:38:04Z`
- `rustc 1.99.1 (58cf8f9c3 2026-10-13)`
- `cargo 1.99.1 (5f94df478 2026-08-27)`
- `go version go1.27.4 linux/amd64`
- `Linux 6.18.33.2-microsoft-standard-WSL2 x86_64`
- `límite de CPU del contenedor (cgroup cpu.max): 400000 100000`

## parte1/01_la_biblioteca

`bash parte1/01_la_biblioteca/demo.sh` · código de salida `0` · 2026-12-04 14:28:38Z

```
--- texto/Cargo.toml
[package]
name = "texto"
version = "0.1.0"
edition = "2024"

# Una biblioteca de Rust pensada para usarse desde fuera:
#   staticlib → libtexto.a, para enlazarla dentro de un programa de Go con cgo (parte 1)
#   cdylib    → libtexto.so en Linux, y texto.wasm con --target wasm32-unknown-unknown (parte 2)
[lib]
crate-type = ["staticlib", "cdylib", "rlib"]

[profile.release]
strip = true
---
$ echo "(compilo texto/ para Linux y genero la cabecera con cbindgen)"
(compilo texto/ para Linux y genero la cabecera con cbindgen)
$ ls -l /w/lib | awk "NR>1 {print \$5, \$9}"
13561692 libtexto.a
325040 libtexto.so
2195 texto.h
$ /cache/cbindgen/bin/cbindgen --version
cbindgen 0.29.4
$ grep -v "^$" /w/lib/texto.h
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
/**
 * Suma dos enteros. Lo más simple que se puede llamar desde fuera: sirve para medir lo que cuesta cruzar.
 */
int64_t texto_sumar(int64_t a,
                    int64_t b);
/**
 * Cuenta las palabras de un texto que llega como puntero y largo: no se copia nada.
 *
 * # Safety
 * `ptr` tiene que apuntar a `len` bytes válidos mientras dura la llamada.
 */
uint64_t texto_contar_palabras(const uint8_t *ptr, uintptr_t len);
/**
 * FNV-1a de 64 bits de un búfer: trabajo de verdad, para comparar con el mismo cálculo en Go.
 *
 * # Safety
 * `ptr` tiene que apuntar a `len` bytes válidos mientras dura la llamada.
 */
uint64_t texto_fnv(const uint8_t *ptr, uintptr_t len);
/**
 * Devuelve el slug de un texto de C. La memoria del resultado es de Rust: quien llama tiene que
 * devolverla con texto_liberar, y con nada más.
 *
 * # Safety
 * `s` tiene que ser un texto de C válido, terminado en cero.
 */
char *texto_slug(const char *s);
/**
 * Devuelve a Rust la memoria de un texto que salió de texto_slug.
 *
 * # Safety
 * `s` tiene que venir de texto_slug, y no se puede liberar dos veces.
 */
void texto_liberar(char *s);
/**
 * Divide. Si b es cero, Rust entra en pánico... y un pánico no puede cruzar a C: el proceso entero aborta.
 */
int64_t texto_dividir(int64_t a,
                      int64_t b);
/**
 * La misma división, pero el pánico se atrapa con catch_unwind y se devuelve un código: 0 bien, -1 mal.
 *
 * # Safety
 * `resultado` tiene que apuntar a un i64 válido.
 */
int32_t texto_dividir_seguro(int64_t a,
                             int64_t b,
                             int64_t *resultado);
/**
 * Duerme `ms` milisegundos: una llamada larga, para ver qué hace el runtime de Go mientras espera a C.
 */
void texto_dormir(uint64_t ms);
/**
 * Reserva `len` bytes dentro de la memoria del módulo y devuelve dónde empiezan.
 */
uint8_t *texto_reservar(uintptr_t len);
/**
 * Devuelve un trozo que salió de texto_reservar.
 *
 * # Safety
 * `p` y `len` tienen que venir de la misma llamada a texto_reservar.
 */
void texto_devolver(uint8_t *p, uintptr_t len);
$ nm -D --defined-only /w/lib/libtexto.so | grep " T texto_" | awk "{print \$3}"
texto_contar_palabras
texto_dividir
texto_dividir_seguro
texto_dormir
texto_fnv
texto_liberar
texto_slug
texto_sumar
$ cd /w/texto && cargo test -q 2>&1 | grep "test result"
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
```

## parte1/02_llamar_desde_go

`bash parte1/02_llamar_desde_go/demo.sh` · código de salida `0` · 2026-12-04 14:28:38Z

```
--- main.go
package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include "lib/texto.h"
*/
import "C"

import (
	"fmt"
	"hash/fnv"
	"unsafe"
)

func main() {
	// Los tipos de C se escriben C.int64_t, C.uint64_t...: Go no convierte solo.
	suma := C.texto_sumar(C.int64_t(40), C.int64_t(2))
	fmt.Println("texto_sumar(40, 2) =", int64(suma))

	datos := []byte("https://go.dev")
	h := C.texto_fnv((*C.uint8_t)(unsafe.Pointer(&datos[0])), C.uintptr_t(len(datos)))
	g := fnv.New64a()
	g.Write(datos)
	fmt.Printf("FNV-1a en Rust: %x\n", uint64(h))
	fmt.Printf("FNV-1a en Go:   %x\n", g.Sum64())
}
---
# primer intento: la libtexto.a tal como sale de cargo
$ go run .
ejemplo: disallowed LTO section ".llvmbc" in #cgo LDFLAGS: /w/go/lib/libtexto.a
$ objdump -h lib/libtexto.a | grep -c llvmbc
292
# le quito las secciones de bitcode de LLVM
$ objcopy --remove-section=.llvmbc --remove-section=.llvmcmd lib/libtexto.a && objdump -h lib/libtexto.a | grep -c llvmbc
0
$ go run .
texto_sumar(40, 2) = 42
FNV-1a en Rust: d682cc0d96ca864d
FNV-1a en Go:   d682cc0d96ca864d
$ go build -o corto-cgo . && ls -l corto-cgo | awk "{print \$5, \"bytes\"}"
4513632 bytes
$ go env CGO_ENABLED CC
1
gcc
```

## parte1/03_textos_y_memoria

`bash parte1/03_textos_y_memoria/demo.sh` · código de salida `0` · 2026-12-04 14:28:38Z

```
--- main.go
package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include <stdlib.h>
#include "lib/texto.h"
*/
import "C"

import (
	"fmt"
	"os"
	"strings"
	"unsafe"
)

// slug: Go → C → Rust → C → Go. Dos copias y dos memorias distintas que liberar.
func slug(s string) string {
	cs := C.CString(s)          // copia el texto a memoria de C (malloc)...
	defer C.free(unsafe.Pointer(cs)) // ...que libera C
	r := C.texto_slug(cs)       // Rust devuelve memoria de Rust...
	defer C.texto_liberar(r)    // ...que libera Rust, con su función
	return C.GoString(r)        // copia el resultado a un string de Go
}

// slugSinLiberar olvida devolverle la memoria a Rust.
func slugSinLiberar(s string) string {
	cs := C.CString(s)
	defer C.free(unsafe.Pointer(cs))
	return C.GoString(C.texto_slug(cs))
}

// contar pasa un []byte de Go sin copiarlo: Rust lee directo de la memoria de Go durante la llamada.
func contar(b []byte) uint64 {
	if len(b) == 0 {
		return 0
	}
	return uint64(C.texto_contar_palabras((*C.uint8_t)(unsafe.Pointer(&b[0])), C.uintptr_t(len(b))))
}

func rssMB() string {
	datos, _ := os.ReadFile("/proc/self/status")
	for _, l := range strings.Split(string(datos), "\n") {
		if strings.HasPrefix(l, "VmRSS:") {
			return strings.TrimSpace(strings.TrimPrefix(l, "VmRSS:"))
		}
	}
	return "?"
}

func main() {
	fmt.Println(slug("¡Hola, Golandia! Go y Rust, juntos"))
	fmt.Println("palabras:", contar([]byte("go y rust juntos, por fin")))
	fmt.Println("al empezar:", rssMB())
	texto := strings.Repeat("Un texto bastante largo para el slug ", 20)
	for range 200_000 {
		slug(texto)
	}
	fmt.Println("200.000 slugs liberando:", rssMB())
	for range 200_000 {
		slugSinLiberar(texto)
	}
	fmt.Println("200.000 slugs sin liberar:", rssMB())
}
---
$ go run .
hola-golandia-go-y-rust-juntos
palabras: 6
al empezar: 4500 kB
200.000 slugs liberando: 9688 kB
200.000 slugs sin liberar: 156632 kB
```

## parte1/04_el_panico

`bash parte1/04_el_panico/demo.sh` · código de salida `0` · 2026-12-04 14:28:38Z

```
--- main.go
package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include "lib/texto.h"
*/
import "C"

import (
	"errors"
	"fmt"
	"os"
)

func dividirSeguro(a, b int64) (int64, error) {
	var r C.int64_t
	if C.texto_dividir_seguro(C.int64_t(a), C.int64_t(b), &r) != 0 {
		return 0, errors.New("texto_dividir_seguro: la división falló en Rust")
	}
	return int64(r), nil
}

func main() {
	if len(os.Args) > 1 && os.Args[1] == "seguro" {
		fmt.Println(dividirSeguro(10, 2))
		fmt.Println(dividirSeguro(1, 0))
		fmt.Println("el programa sigue")
		return
	}
	defer func() { fmt.Println("recover:", recover()) }() // ¿lo atrapa recover? No.
	fmt.Println("10 / 2 =", C.texto_dividir(10, 2))
	fmt.Println("1 / 0 =", C.texto_dividir(1, 0))
	fmt.Println("nunca llego aquí")
}
---
$ go build -o divide . && ./divide 2>&1 | grep -E "10 / 2|panicked|divide by zero|cannot unwind|SIGABRT|recover"; echo "[codigo de salida: ${PIPESTATUS[0]}]"
10 / 2 = 5
thread '<unnamed>' (575) panicked at src/lib.rs:78:5:
attempt to divide by zero
thread '<unnamed>' (575) panicked at /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/core/src/panicking.rs:225:5:
panic in a function that cannot unwind
SIGABRT: abort
[codigo de salida: 2]
$ ./divide seguro
5 <nil>

thread '<unnamed>' (582) panicked at src/lib.rs:87:39:
attempt to divide by zero
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
0 texto_dividir_seguro: la división falló en Rust
el programa sigue
```

## parte1/05_el_binario

`bash parte1/05_el_binario/demo.sh` · código de salida `0` · 2026-12-04 14:28:38Z

```
$ go build -o con-cgo . && ldd con-cgo
	linux-vdso.so.1 (0x0000763ae4d8d000)
	libgcc_s.so.1 => /lib/x86_64-linux-gnu/libgcc_s.so.1 (0x0000763ae4d51000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x0000763ae4b5d000)
	/lib64/ld-linux-x86-64.so.2 (0x0000763ae4d8f000)
$ CGO_ENABLED=0 go build -o sin-cgo . 2>&1 | head -3
package ejemplo: build constraints exclude all Go files in /w/go
$ go build -ldflags "-linkmode external -extldflags -static" -o estatico . 2>&1 | head -3; ldd estatico; ls -l estatico | awk "{print \$5, \"bytes\"}"
# ejemplo
/usr/bin/ld: /w/go/lib/libtexto.a(std-7e719de9c4abc98f.std.68c81ae915296b05-cgu.0.rcgu.o): in function `std::sys::net::connection::socket::lookup_host::{closure#0}':
/rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/std/src/sys/net/connection/socket/mod.rs:356:(.text._RNCNvNtNtNtNtCs8ZKwes1zzDd_3std3sys3net10connection6socket11lookup_host0Bb_+0x54): warning: Using 'getaddrinfo' in statically linked applications requires at runtime the shared libraries from the glibc version used for linking
	not a dynamic executable
5633216 bytes
$ GOOS=windows go build -o corto.exe . 2>&1 | head -3
package ejemplo: build constraints exclude all Go files in /w/go
$ GOARCH=arm64 go build -o corto-arm . 2>&1 | head -3
package ejemplo: build constraints exclude all Go files in /w/go
# la versión dinámica: #cgo LDFLAGS: -L${SRCDIR}/lib -ltexto -lm
$ go build -o dinamico . && ldd dinamico | grep texto; ./dinamico; echo "[codigo de salida: $?]"
	libtexto.so => not found
./dinamico: error while loading shared libraries: libtexto.so: cannot open shared object file: No such file or directory
[codigo de salida: 127]
$ LD_LIBRARY_PATH=$PWD/lib ./dinamico
texto_sumar(40, 2) = 42
FNV-1a en Rust: d682cc0d96ca864d
FNV-1a en Go:   d682cc0d96ca864d
```
## parte2/01_compilar_a_wasm

`bash parte2/01_compilar_a_wasm/demo.sh` · código de salida `0` · 2026-12-04 14:31:07Z

```
$ rustup target list --installed | grep wasm
wasm32-unknown-unknown
wasm32-wasip1
$ ls -l /w/lib/texto.wasm | awk "{print \$5, \"bytes\"}"
30564 bytes
$ go run .
exporta 9 funciones:
  texto_contar_palabras[127 127] -> [126]
  texto_devolver[127 127] -> []
  texto_dividir[126 126] -> [126]
  texto_dividir_seguro[126 126 127] -> [127]
  texto_fnv[127 127] -> [126]
  texto_liberar[127] -> []
  texto_reservar[127] -> [127]
  texto_slug[127] -> [127]
  texto_sumar[126 126] -> [126]
importa 0 funciones
```

## parte2/02_llamar_con_wazero

`bash parte2/02_llamar_con_wazero/demo.sh` · código de salida `0` · 2026-12-04 14:31:07Z

```
--- main.go
package main

import (
	"context"
	_ "embed"
	"fmt"
	"hash/fnv"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
)

//go:embed lib/texto.wasm
var textoWasm []byte // el módulo va DENTRO del binario de Go

func main() {
	ctx := context.Background()
	r := wazero.NewRuntime(ctx) // wazero: un runtime de WebAssembly escrito en Go puro, sin cgo
	defer r.Close(ctx)
	mod, err := r.Instantiate(ctx, textoWasm)
	if err != nil {
		panic(err)
	}

	// Los argumentos y los resultados viajan como uint64; api.EncodeI64 y api.DecodeI64... convierten.
	res, err := mod.ExportedFunction("texto_sumar").Call(ctx, api.EncodeI64(40), api.EncodeI64(2))
	if err != nil {
		panic(err)
	}
	fmt.Println("texto_sumar(40, 2) =", int64(res[0]))

	// Para pasar bytes, se copian a la memoria del módulo: Rust no puede leer la memoria de Go.
	datos := []byte("https://go.dev")
	ptr, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(datos)))
	mod.Memory().Write(uint32(ptr[0]), datos)
	h, _ := mod.ExportedFunction("texto_fnv").Call(ctx, ptr[0], uint64(len(datos)))
	mod.ExportedFunction("texto_devolver").Call(ctx, ptr[0], uint64(len(datos)))
	g := fnv.New64a()
	g.Write(datos)
	fmt.Printf("FNV-1a en Rust (wasm): %x\n", h[0])
	fmt.Printf("FNV-1a en Go:          %x\n", g.Sum64())
}
---
$ go run .
texto_sumar(40, 2) = 42
FNV-1a en Rust (wasm): d682cc0d96ca864d
FNV-1a en Go:          d682cc0d96ca864d
$ CGO_ENABLED=0 go build -o con-wasm . && ls -l con-wasm | awk "{print \$5, \"bytes\"}" && ldd con-wasm
7294162 bytes
	not a dynamic executable
$ GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -o con-wasm.exe . && file con-wasm.exe | cut -d, -f1
con-wasm.exe: PE32+ executable for MS Windows 10.00 (console)
$ GOOS=darwin GOARCH=arm64 CGO_ENABLED=0 go build -o con-wasm-mac . && file con-wasm-mac
con-wasm-mac: Mach-O 64-bit arm64 executable, flags:<|DYLDLINK|PIE>
$ GOARCH=arm64 CGO_ENABLED=0 go build -o con-wasm-arm . && file con-wasm-arm | cut -d, -f1,2
con-wasm-arm: ELF 64-bit LSB executable, ARM aarch64
```

## parte2/03_textos_en_la_memoria

`bash parte2/03_textos_en_la_memoria/demo.sh` · código de salida `0` · 2026-12-04 14:31:07Z

```
--- main.go
package main

import (
	"context"
	_ "embed"
	"fmt"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
)

//go:embed lib/texto.wasm
var textoWasm []byte

// Texto lleva bytes de Go a la memoria del módulo, y los devuelve al terminar.
type Texto struct {
	mod      api.Module
	ptr, len uint64
}

func Escribir(ctx context.Context, mod api.Module, b []byte) Texto {
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(b)))
	mod.Memory().Write(uint32(r[0]), b)
	return Texto{mod, r[0], uint64(len(b))}
}

func (t Texto) Devolver(ctx context.Context) {
	t.mod.ExportedFunction("texto_devolver").Call(ctx, t.ptr, t.len)
}

// leerCString lee un texto terminado en cero de la memoria del módulo.
func leerCString(mod api.Module, ptr uint32) string {
	var b []byte
	for {
		c, ok := mod.Memory().ReadByte(ptr)
		if !ok || c == 0 {
			return string(b)
		}
		b = append(b, c)
		ptr++
	}
}

func main() {
	ctx := context.Background()
	r := wazero.NewRuntime(ctx)
	defer r.Close(ctx)
	mod, _ := r.Instantiate(ctx, textoWasm)

	frase := Escribir(ctx, mod, []byte("go y rust juntos, por fin"))
	n, _ := mod.ExportedFunction("texto_contar_palabras").Call(ctx, frase.ptr, frase.len)
	frase.Devolver(ctx)
	fmt.Println("palabras:", n[0])

	entrada := Escribir(ctx, mod, []byte("¡Hola, Golandia! Go y Rust, juntos\x00")) // con el cero de C al final
	s, _ := mod.ExportedFunction("texto_slug").Call(ctx, entrada.ptr)
	fmt.Println(leerCString(mod, uint32(s[0])))
	mod.ExportedFunction("texto_liberar").Call(ctx, s[0])
	entrada.Devolver(ctx)

	fmt.Println("memoria del módulo:", mod.Memory().Size()/1024, "KiB")
}
---
$ go run .
palabras: 6
hola-golandia-go-y-rust-juntos
memoria del módulo: 1152 KiB
```

## parte2/04_panico_y_caja

`bash parte2/04_panico_y_caja/demo.sh` · código de salida `0` · 2026-12-04 14:31:13Z

```
--- main.go
package main

import (
	"context"
	_ "embed"
	"fmt"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/api"
)

//go:embed lib/texto.wasm
var textoWasm []byte

func main() {
	ctx := context.Background()

	// 1 · Un pánico de Rust dentro de wasm: el módulo «revienta», pero Go recibe un error y sigue.
	r := wazero.NewRuntime(ctx)
	mod, _ := r.Instantiate(ctx, textoWasm)
	dividir := mod.ExportedFunction("texto_dividir")
	res, err := dividir.Call(ctx, api.EncodeI64(10), api.EncodeI64(2))
	fmt.Println("10 / 2 =", int64(res[0]), err)
	_, err = dividir.Call(ctx, api.EncodeI64(1), api.EncodeI64(0))
	fmt.Println("1 / 0 → error:", err)
	fmt.Println("el programa de Go sigue")
	r.Close(ctx)

	// 2 · Un límite de memoria: el módulo no puede pasar de 64 páginas de 64 KiB (4 MiB).
	limitado := wazero.NewRuntimeWithConfig(ctx, wazero.NewRuntimeConfig().WithMemoryLimitPages(64))
	defer limitado.Close(ctx)
	mod2, _ := limitado.Instantiate(ctx, textoWasm)
	_, err = mod2.ExportedFunction("texto_reservar").Call(ctx, 1<<20) // 1 MiB: cabe
	fmt.Println("reservar 1 MiB:", err)
	_, err = mod2.ExportedFunction("texto_reservar").Call(ctx, 16<<20) // 16 MiB: no cabe
	fmt.Println("reservar 16 MiB →", err)
}
---
$ go run . 2>&1 | grep -v "^[[:space:]]*[.][$]"
10 / 2 = 5 <nil>
1 / 0 → error: wasm error: unreachable
wasm stack trace:
el programa de Go sigue
reservar 1 MiB: <nil>
reservar 16 MiB → wasm error: unreachable
wasm stack trace:
```

## parte2/05_un_programa_wasi

`bash parte2/05_un_programa_wasi/demo.sh` · código de salida `0` · 2026-12-04 14:31:07Z

```
--- hola/src/main.rs
// Un programa de Rust normal, con main y println, compilado para WASI (wasm32-wasip1).
use std::fs;

fn main() {
    println!("hola desde Rust, dentro de Go");
    let args: Vec<String> = std::env::args().collect();
    println!("argumentos: {:?}", args);
    for ruta in ["/etc/hostname", "/datos/saludo.txt"] {
        match fs::read_to_string(ruta) {
            Ok(t) => println!("{ruta}: {}", t.trim()),
            Err(e) => println!("{ruta}: {e}"),
        }
    }
}
---
$ cd /w/hola && CARGO_TARGET_DIR=/cache/target/c3_hola cargo build -q --release --target wasm32-wasip1 && cp /cache/target/c3_hola/wasm32-wasip1/release/hola.wasm /w/lib/ && ls -l /w/lib/hola.wasm | awk "{print \$5, \"bytes\"}"
92283 bytes
--- main.go
package main

import (
	"context"
	_ "embed"
	"os"

	"github.com/tetratelabs/wazero"
	"github.com/tetratelabs/wazero/imports/wasi_snapshot_preview1"
)

//go:embed lib/hola.wasm
var holaWasm []byte

// Corre un programa WASI. Solo ve lo que Go le da: su salida, sus argumentos y UNA carpeta, montada en /datos.
func main() {
	ctx := context.Background()
	r := wazero.NewRuntime(ctx)
	defer r.Close(ctx)
	wasi_snapshot_preview1.MustInstantiate(ctx, r)
	cfg := wazero.NewModuleConfig().
		WithStdout(os.Stdout).WithStderr(os.Stderr).
		WithArgs("hola", "--saludo").
		WithFSConfig(wazero.NewFSConfig().WithReadOnlyDirMount("./datos", "/datos"))
	if _, err := r.InstantiateWithConfig(ctx, holaWasm, cfg); err != nil {
		panic(err)
	}
}
---
$ go run .
hola desde Rust, dentro de Go
argumentos: ["hola", "--saludo"]
/etc/hostname: No such file or directory (os error 44)
/datos/saludo.txt: este archivo sí se ve
```
## parte3/01_una_suma

`bash parte3/01_una_suma/demo.sh` · código de salida `0` · 2026-12-04 14:34:12Z

```
--- suma_test.go
package main

import (
	"testing"

	"github.com/tetratelabs/wazero/api"
)

var sumidero int64

// Lo mismo cuatro veces: sumar dos enteros. Lo que cambia es la frontera que se cruza.
func BenchmarkSumarGo(b *testing.B) {
	for i := 0; b.Loop(); i++ {
		sumidero = sumarGo(sumidero, int64(i))
	}
}

func BenchmarkSumarCgo(b *testing.B) {
	for i := 0; b.Loop(); i++ {
		sumidero = sumarCgo(sumidero, int64(i))
	}
}

func BenchmarkSumarWasm(b *testing.B) {
	f := modulo(false).ExportedFunction("texto_sumar")
	pila := make([]uint64, 2) // CallWithStack no reserva memoria en cada llamada
	for i := 0; b.Loop(); i++ {
		pila[0], pila[1] = api.EncodeI64(sumidero), api.EncodeI64(int64(i))
		f.CallWithStack(ctx, pila)
		sumidero = int64(pila[0])
	}
}

func BenchmarkSumarWasmInterprete(b *testing.B) {
	f := modulo(true).ExportedFunction("texto_sumar")
	pila := make([]uint64, 2)
	for i := 0; b.Loop(); i++ {
		pila[0], pila[1] = api.EncodeI64(sumidero), api.EncodeI64(int64(i))
		f.CallWithStack(ctx, pila)
		sumidero = int64(pila[0])
	}
}

func TestLosCuatroSumanIgual(t *testing.T) {
	f := modulo(false).ExportedFunction("texto_sumar")
	r, _ := f.Call(ctx, api.EncodeI64(40), api.EncodeI64(2))
	if sumarGo(40, 2) != 42 || sumarCgo(40, 2) != 42 || int64(r[0]) != 42 {
		t.Fatal("no suman lo mismo")
	}
}
---
$ go test -run TestLosCuatroSumanIgual -v . 2>&1 | grep -E "^(--- |ok)"
--- PASS: TestLosCuatroSumanIgual (0.01s)
ok  	ejemplo	0.011s
# corrida 1
$ go test -run XXX -bench Sumar -benchtime 2s . | grep -E "^Benchmark"
BenchmarkSumarGo-4               	1000000000	         1.403 ns/op
BenchmarkSumarCgo-4              	128298529	        18.70 ns/op
BenchmarkSumarWasm-4             	262348723	         9.151 ns/op
BenchmarkSumarWasmInterprete-4   	69316843	        34.78 ns/op
# corrida 2
$ go test -run XXX -bench Sumar -benchtime 2s . | grep -E "^Benchmark"
BenchmarkSumarGo-4               	1000000000	         1.394 ns/op
BenchmarkSumarCgo-4              	125782773	        19.08 ns/op
BenchmarkSumarWasm-4             	260794020	         9.168 ns/op
BenchmarkSumarWasmInterprete-4   	62171413	        35.09 ns/op
```

## parte3/02_un_mega_de_datos

`bash parte3/02_un_mega_de_datos/demo.sh` · código de salida `0` · 2026-12-04 14:34:12Z

```
--- fnv_test.go
package main

import (
	"hash/fnv"
	"testing"
)

// Un mega de datos: el trabajo dentro de la función pesa más que cruzar la frontera.
var datos = func() []byte {
	b := make([]byte, 1<<20)
	for i := range b {
		b[i] = byte(i * 31)
	}
	return b
}()

var resultado uint64

func BenchmarkFnvGo(b *testing.B) {
	b.SetBytes(int64(len(datos)))
	for b.Loop() {
		h := fnv.New64a()
		h.Write(datos)
		resultado = h.Sum64()
	}
}

func BenchmarkFnvCgo(b *testing.B) {
	b.SetBytes(int64(len(datos)))
	for b.Loop() {
		resultado = fnvCgo(datos) // Rust lee la memoria de Go: sin copiar
	}
}

func BenchmarkFnvWasm(b *testing.B) {
	mod := modulo(false)
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(datos)))
	f := mod.ExportedFunction("texto_fnv")
	b.SetBytes(int64(len(datos)))
	for b.Loop() {
		mod.Memory().Write(uint32(r[0]), datos) // hay que copiar el mega a la memoria del módulo, cada vez
		res, _ := f.Call(ctx, r[0], uint64(len(datos)))
		resultado = res[0]
	}
}

func TestLosTresDanLoMismo(t *testing.T) {
	h := fnv.New64a()
	h.Write(datos)
	mod := modulo(false)
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, uint64(len(datos)))
	mod.Memory().Write(uint32(r[0]), datos)
	w, _ := mod.ExportedFunction("texto_fnv").Call(ctx, r[0], uint64(len(datos)))
	if h.Sum64() != fnvCgo(datos) || h.Sum64() != w[0] {
		t.Fatalf("Go %x · cgo %x · wasm %x", h.Sum64(), fnvCgo(datos), w[0])
	}
	t.Logf("los tres: %x", h.Sum64())
}
---
$ go test -run TestLosTresDanLoMismo -v . 2>&1 | grep -E "^(--- |ok)|los tres"
    fnv_test.go:57: los tres: 6ff0db7a87522325
--- PASS: TestLosTresDanLoMismo (0.01s)
ok  	ejemplo	0.015s
# corrida 1
$ go test -run XXX -bench Fnv -benchtime 2s . | grep -E "^Benchmark"
BenchmarkFnvGo-4     	    3048	    792648 ns/op	1322.88 MB/s
BenchmarkFnvCgo-4    	    3039	    793106 ns/op	1322.11 MB/s
BenchmarkFnvWasm-4   	    2634	    831920 ns/op	1260.43 MB/s
# corrida 2
$ go test -run XXX -bench Fnv -benchtime 2s . | grep -E "^Benchmark"
BenchmarkFnvGo-4     	    3052	    789033 ns/op	1328.94 MB/s
BenchmarkFnvCgo-4    	    3046	    792715 ns/op	1322.77 MB/s
BenchmarkFnvWasm-4   	    2905	    832904 ns/op	1258.94 MB/s
```

## parte3/03_lo_que_cuesta_copiar

`bash parte3/03_lo_que_cuesta_copiar/demo.sh` · código de salida `0` · 2026-12-04 14:34:50Z

```
--- copiar_test.go
package main

import (
	"fmt"
	"testing"
)

var total uint64

// ¿Desde qué tamaño compensa cruzar? El mismo FNV con 16 bytes, 1 KiB y 64 KiB, por cgo y por wasm.
func BenchmarkCruzar(b *testing.B) {
	mod := modulo(false)
	r, _ := mod.ExportedFunction("texto_reservar").Call(ctx, 1<<16)
	f := mod.ExportedFunction("texto_fnv")
	for _, n := range []int{16, 1 << 10, 1 << 16} {
		datos := make([]byte, n)
		b.Run(fmt.Sprintf("cgo/%d", n), func(b *testing.B) {
			for b.Loop() {
				total += fnvCgo(datos)
			}
		})
		b.Run(fmt.Sprintf("wasm/%d", n), func(b *testing.B) {
			for b.Loop() {
				mod.Memory().Write(uint32(r[0]), datos)
				res, _ := f.Call(ctx, r[0], uint64(n))
				total += res[0]
			}
		})
	}
}
---
# corrida 1
$ go test -run XXX -bench Cruzar -benchtime 2s . | grep -E "^Benchmark"
BenchmarkCruzar/cgo/16-4         	125752940	        19.08 ns/op
BenchmarkCruzar/wasm/16-4        	70961095	        32.03 ns/op
BenchmarkCruzar/cgo/1024-4       	 3156205	       760.0 ns/op
BenchmarkCruzar/wasm/1024-4      	 2994711	       802.9 ns/op
BenchmarkCruzar/cgo/65536-4      	   48141	     49701 ns/op
BenchmarkCruzar/wasm/65536-4     	   47731	     50326 ns/op
# corrida 2
$ go test -run XXX -bench Cruzar -benchtime 2s . | grep -E "^Benchmark"
BenchmarkCruzar/cgo/16-4         	126017162	        19.04 ns/op
BenchmarkCruzar/wasm/16-4        	72619166	        32.22 ns/op
BenchmarkCruzar/cgo/1024-4       	 3155778	       760.7 ns/op
BenchmarkCruzar/wasm/1024-4      	 3001124	       797.7 ns/op
BenchmarkCruzar/cgo/65536-4      	   48787	     49222 ns/op
BenchmarkCruzar/wasm/65536-4     	   47853	     50394 ns/op
```
## parte3/04_reservar_en_cada_llamada

`bash parte3/04_reservar_en_cada_llamada/demo.sh` · código de salida `0` · 2026-12-04 14:36:12Z

```
--- llamar_test.go
package main

import (
	"testing"

	"github.com/tetratelabs/wazero/api"
)

var otro uint64

// La misma suma por wasm, de dos formas: Call (cómoda: reserva un slice para los resultados en cada llamada)
// y CallWithStack (reutiliza el mismo slice). -benchmem enseña las reservas de memoria por llamada.
func BenchmarkWasmCall(b *testing.B) {
	f := modulo(false).ExportedFunction("texto_sumar")
	for i := 0; b.Loop(); i++ {
		r, _ := f.Call(ctx, api.EncodeI64(int64(otro)), api.EncodeI64(int64(i)))
		otro = r[0]
	}
}

func BenchmarkWasmCallWithStack(b *testing.B) {
	f := modulo(false).ExportedFunction("texto_sumar")
	pila := make([]uint64, 2)
	for i := 0; b.Loop(); i++ {
		pila[0], pila[1] = otro, api.EncodeI64(int64(i))
		f.CallWithStack(ctx, pila)
		otro = pila[0]
	}
}

func BenchmarkCgo(b *testing.B) {
	for i := 0; b.Loop(); i++ {
		otro = uint64(sumarCgo(int64(otro), int64(i)))
	}
}
---
# corrida 1
$ go test -run XXX -bench . -benchmem -benchtime 2s . | grep -E "^Benchmark"
BenchmarkWasmCall-4            	100000000	        22.64 ns/op	      32 B/op	       2 allocs/op
BenchmarkWasmCallWithStack-4   	263311180	         9.137 ns/op	       0 B/op	       0 allocs/op
BenchmarkCgo-4                 	127539388	        18.82 ns/op	       0 B/op	       0 allocs/op
# corrida 2
$ go test -run XXX -bench . -benchmem -benchtime 2s . | grep -E "^Benchmark"
BenchmarkWasmCall-4            	100000000	        22.77 ns/op	      32 B/op	       2 allocs/op
BenchmarkWasmCallWithStack-4   	262659356	         9.161 ns/op	       0 B/op	       0 allocs/op
BenchmarkCgo-4                 	124831436	        19.22 ns/op	       0 B/op	       0 allocs/op
```
## parte4/01_compilar_para_todos

`bash parte4/01_compilar_para_todos/demo.sh` · código de salida `0` · 2026-12-04 14:38:04Z

```
# linux/amd64
$ cd cgo && GOOS=linux GOARCH=amd64 go build -o /dev/null .
[codigo de salida: 0]
$ cd wasm && GOOS=linux GOARCH=amd64 CGO_ENABLED=0 go build -o /dev/null .
[codigo de salida: 0]
# linux/arm64
$ cd cgo && GOOS=linux GOARCH=arm64 go build -o /dev/null .
package ejemplo: build constraints exclude all Go files in /w/cgo
[codigo de salida: 1]
$ cd wasm && GOOS=linux GOARCH=arm64 CGO_ENABLED=0 go build -o /dev/null .
[codigo de salida: 0]
# windows/amd64
$ cd cgo && GOOS=windows GOARCH=amd64 go build -o /dev/null .
package ejemplo: build constraints exclude all Go files in /w/cgo
[codigo de salida: 1]
$ cd wasm && GOOS=windows GOARCH=amd64 CGO_ENABLED=0 go build -o /dev/null .
[codigo de salida: 0]
# darwin/arm64
$ cd cgo && GOOS=darwin GOARCH=arm64 go build -o /dev/null .
package ejemplo: build constraints exclude all Go files in /w/cgo
[codigo de salida: 1]
$ cd wasm && GOOS=darwin GOARCH=arm64 CGO_ENABLED=0 go build -o /dev/null .
[codigo de salida: 0]
```

## parte4/02_hilos_bloqueados

`bash parte4/02_hilos_bloqueados/demo.sh` · código de salida `0` · 2026-12-04 14:38:04Z

```
--- main.go
package main

/*
#cgo LDFLAGS: ${SRCDIR}/lib/libtexto.a -lm
#include "lib/texto.h"
*/
import "C"

import (
	"fmt"
	"os"
	"strings"
	"sync"
	"time"
)

func hilos() string {
	datos, _ := os.ReadFile("/proc/self/status")
	for _, l := range strings.Split(string(datos), "\n") {
		if strings.HasPrefix(l, "Threads:") {
			return strings.TrimSpace(strings.TrimPrefix(l, "Threads:"))
		}
	}
	return "?"
}

// 200 goroutines esperan 300 ms cada una: primero con time.Sleep, después dentro de una llamada de cgo.
func main() {
	fmt.Println("hilos al empezar:", hilos())
	for _, modo := range []string{"time.Sleep", "cgo"} {
		var wg sync.WaitGroup
		inicio := time.Now()
		for range 200 {
			wg.Go(func() {
				if modo == "cgo" {
					C.texto_dormir(300) // la goroutine se queda con su hilo mientras C no vuelve
				} else {
					time.Sleep(300 * time.Millisecond) // la goroutine se aparca y el hilo queda libre
				}
			})
		}
		time.Sleep(150 * time.Millisecond)
		fmt.Printf("%-10s hilos a mitad: %s\n", modo, hilos())
		wg.Wait()
		fmt.Printf("%-10s terminó en %v\n", modo, time.Since(inicio).Round(10*time.Millisecond))
	}
	fmt.Println("hilos al final:", hilos())
}
---
$ go run .
hilos al empezar: 6
time.Sleep hilos a mitad: 7
time.Sleep terminó en 300ms
cgo        hilos a mitad: 204
cgo        terminó en 310ms
hilos al final: 204
```

## parte4/03_tiempo_de_compilar

`bash parte4/03_tiempo_de_compilar/demo.sh` · código de salida `0` · 2026-12-04 14:38:04Z

```
# compilación limpia del programa de Go, sin caché (la biblioteca de Rust ya compilada), dos veces
# corrida 1
$ cd cgo && GOCACHE=$(mktemp -d) /usr/bin/time -f "%e s" go build -o con-cgo .
2.46 s
$ cd wasm && GOCACHE=$(mktemp -d) CGO_ENABLED=0 /usr/bin/time -f "%e s" go build -o con-wasm .
4.08 s
# corrida 2
$ cd cgo && GOCACHE=$(mktemp -d) /usr/bin/time -f "%e s" go build -o con-cgo .
2.03 s
$ cd wasm && GOCACHE=$(mktemp -d) CGO_ENABLED=0 /usr/bin/time -f "%e s" go build -o con-wasm .
4.00 s
# los binarios
$ ls -l cgo/con-cgo wasm/con-wasm
4513624 cgo/con-cgo
7294058 wasm/con-wasm
```
