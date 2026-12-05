# SALIDA — El mismo proyecto en Go y en Rust

> Generado por `ejecutar_todo.py`. **No se escribe a mano.** Cada lección lleva la fecha en que se
> ejecutó por última vez. Las partes 1-3 corren dentro de gl-crg-constructor:1; la 4 y la 5, en la
> máquina, manejando Docker.

- última ejecución: `2026-12-04 14:23:38Z`
- `rustc 1.99.1 (58cf8f9c3 2026-10-13)`
- `cargo 1.99.1 (5f94df478 2026-08-27)`
- `go version go1.27.4 linux/amd64`
- `límite de CPU del contenedor (cgroup cpu.max): 400000 100000`

## parte1/01_el_proyecto

`parte1/01_el_proyecto/demo.sh` · código de salida `0` · 2026-12-04 13:23:35Z

```
$ find go rust -type f -not -path "*/target/*" | sort
go/almacen.go
go/enlace.go
go/enlace_test.go
go/go.mod
go/main.go
rust/Cargo.lock
rust/Cargo.toml
rust/src/almacen.rs
rust/src/enlace.rs
rust/src/main.rs
$ cat go/go.mod
module corto

go 1.27
$ sed -n "/dependencies/,\$p" rust/Cargo.toml
[dependencies]
anyhow = "1"
clap = { version = "4", features = ["derive"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
thiserror = "2"
url = "2"
$ cd go && go list -m all | wc -l
1
$ cd rust && cargo tree --prefix none -e normal | sort -u | wc -l
70
$ ls -l /usr/local/bin/corto-go /usr/local/bin/corto-rs | awk "{print \$5, \$9}"
4215687 /usr/local/bin/corto-go
1536984 /usr/local/bin/corto-rs
```

## parte1/02_agregar_y_validar

`parte1/02_agregar_y_validar/demo.sh` · código de salida `0` · 2026-12-04 13:23:35Z

```
--- go/enlace.go
package main

import (
	"errors"
	"fmt"
	"hash/fnv"
	"net/url"
)

const alfabeto = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

// Codigo da 7 caracteres en base 62 a partir del hash FNV-1a de 64 bits de la URL.
// El mismo algoritmo en Go y en Rust: la misma URL da el mismo código en los dos.
func Codigo(u string) string {
	h := fnv.New64a()
	h.Write([]byte(u))
	n := h.Sum64()
	b := make([]byte, 7)
	for i := range b {
		b[i] = alfabeto[n%62]
		n /= 62
	}
	return string(b)
}

var (
	ErrEsquema = errors.New("la URL tiene que empezar por http:// o https://")
	ErrSinHost = errors.New("la URL no tiene servidor")
)

// Validar acepta solo URLs http o https con servidor.
func Validar(s string) error {
	u, err := url.Parse(s)
	if err != nil {
		return fmt.Errorf("URL inválida: %w", err)
	}
	if u.Scheme != "http" && u.Scheme != "https" {
		return ErrEsquema
	}
	if u.Host == "" {
		return ErrSinHost
	}
	return nil
}
---
--- rust/src/enlace.rs
use thiserror::Error;

#[derive(Debug, Error, PartialEq)]
pub enum ErrorEnlace {
    #[error("URL inválida: {0}")]
    Invalida(String),
    #[error("la URL tiene que empezar por http:// o https://")]
    Esquema,
    #[error("la URL no tiene servidor")]
    SinHost,
}

const ALFABETO: &[u8] = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";

/// 7 caracteres en base 62 a partir del hash FNV-1a de 64 bits de la URL.
/// El mismo algoritmo en Go y en Rust: la misma URL da el mismo código en los dos.
pub fn codigo(u: &str) -> String {
    let mut n: u64 = 0xcbf29ce484222325; // FNV-1a: base y primo de 64 bits
    for b in u.bytes() {
        n ^= b as u64;
        n = n.wrapping_mul(0x100000001b3);
    }
    let mut c = String::with_capacity(7);
    for _ in 0..7 {
        c.push(ALFABETO[(n % 62) as usize] as char);
        n /= 62;
    }
    c
}

/// Acepta solo URLs http o https con servidor.
pub fn validar(s: &str) -> Result<(), ErrorEnlace> {
    let u = url::Url::parse(s).map_err(|e| ErrorEnlace::Invalida(e.to_string()))?;
    if u.scheme() != "http" && u.scheme() != "https" {
        return Err(ErrorEnlace::Esquema);
    }
    if u.host_str().unwrap_or("").is_empty() {
        return Err(ErrorEnlace::SinHost);
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn codigo_estable() {
        let c = codigo("https://go.dev");
        assert_eq!(c.len(), 7);
        assert_eq!(c, codigo("https://go.dev"));
        assert_ne!(c, codigo("https://go.dev/"));
    }

    #[test]
    fn validar_urls() {
        assert_eq!(validar("https://go.dev"), Ok(()));
        assert_eq!(validar("ftp://go.dev"), Err(ErrorEnlace::Esquema));
        assert!(validar("https://").is_err());
    }
}
---
$ CORTO_ARCHIVO=go.json corto-go agregar https://go.dev
ZRA12Rz
$ CORTO_ARCHIVO=rs.json corto-rs agregar https://go.dev
ZRA12Rz
$ CORTO_ARCHIVO=go.json corto-go agregar https://www.rust-lang.org
CLYAKSq
$ CORTO_ARCHIVO=rs.json corto-rs agregar https://www.rust-lang.org
CLYAKSq
$ CORTO_ARCHIVO=go.json corto-go agregar https://go.dev
ZRA12Rz (ya estaba)
$ CORTO_ARCHIVO=rs.json corto-rs agregar https://go.dev
ZRA12Rz (ya estaba)
# URLs que no valen
$ CORTO_ARCHIVO=go.json corto-go agregar 'ftp://go.dev'; echo "[codigo de salida: $?]"
error: la URL tiene que empezar por http:// o https://
[codigo de salida: 1]
$ CORTO_ARCHIVO=rs.json corto-rs agregar 'ftp://go.dev'; echo "[codigo de salida: $?]"
error: la URL tiene que empezar por http:// o https://
[codigo de salida: 1]
$ CORTO_ARCHIVO=go.json corto-go agregar 'https://'; echo "[codigo de salida: $?]"
error: la URL no tiene servidor
[codigo de salida: 1]
$ CORTO_ARCHIVO=rs.json corto-rs agregar 'https://'; echo "[codigo de salida: $?]"
error: URL inválida: empty host
[codigo de salida: 1]
$ CORTO_ARCHIVO=go.json corto-go agregar 'go.dev'; echo "[codigo de salida: $?]"
error: la URL tiene que empezar por http:// o https://
[codigo de salida: 1]
$ CORTO_ARCHIVO=rs.json corto-rs agregar 'go.dev'; echo "[codigo de salida: $?]"
error: URL inválida: relative URL without a base
[codigo de salida: 1]
$ CORTO_ARCHIVO=go.json corto-go agregar 'http://[::1'; echo "[codigo de salida: $?]"
error: URL inválida: parse "http://[::1": missing ']' in host
[codigo de salida: 1]
$ CORTO_ARCHIVO=rs.json corto-rs agregar 'http://[::1'; echo "[codigo de salida: $?]"
error: URL inválida: invalid IPv6 address
[codigo de salida: 1]
```

## parte1/03_listar_y_abrir

`parte1/03_listar_y_abrir/demo.sh` · código de salida `0` · 2026-12-04 13:23:35Z

```
$ CORTO_ARCHIVO=go.json corto-go listar
CLYAKSq https://www.rust-lang.org
ZRA12Rz https://go.dev
kydmnAV https://docs.rs
n8POYGC https://pkg.go.dev
vo2zBfy https://example.com/buscar?q=go&orden=1
$ CORTO_ARCHIVO=rs.json corto-rs listar
CLYAKSq https://www.rust-lang.org
ZRA12Rz https://go.dev
kydmnAV https://docs.rs
n8POYGC https://pkg.go.dev
vo2zBfy https://example.com/buscar?q=go&orden=1
$ cat go.json
[
  {
    "codigo": "CLYAKSq",
    "url": "https://www.rust-lang.org"
  },
  {
    "codigo": "ZRA12Rz",
    "url": "https://go.dev"
  },
  {
    "codigo": "kydmnAV",
    "url": "https://docs.rs"
  },
  {
    "codigo": "n8POYGC",
    "url": "https://pkg.go.dev"
  },
  {
    "codigo": "vo2zBfy",
    "url": "https://example.com/buscar?q=go&orden=1"
  }
]
$ sha256sum go.json rs.json
fae4d5f775af74875d732fdaf2002fa85dad5b944c9259387643973d9820d06c  go.json
fae4d5f775af74875d732fdaf2002fa85dad5b944c9259387643973d9820d06c  rs.json
$ CORTO_ARCHIVO=go.json corto-go abrir $(CORTO_ARCHIVO=go.json corto-go listar | head -1 | cut -d" " -f1)
https://www.rust-lang.org
$ CORTO_ARCHIVO=rs.json corto-rs abrir NOEXIST; echo "[codigo de salida: $?]"
error: no existe el código NOEXIST
[codigo de salida: 1]
$ CORTO_ARCHIVO=go.json corto-go abrir NOEXIST; echo "[codigo de salida: $?]"
error: no existe el código NOEXIST
[codigo de salida: 1]
$ echo "{roto" > roto.json; CORTO_ARCHIVO=roto.json corto-go listar; CORTO_ARCHIVO=roto.json corto-rs listar; echo "[codigo de salida: $?]"
error: leyendo roto.json: invalid character 'r' looking for beginning of object key string
error: leyendo roto.json: invalid type: map, expected a sequence at line 1 column 0
[codigo de salida: 1]
```

## parte1/04_ayuda_y_errores

`parte1/04_ayuda_y_errores/demo.sh` · código de salida `0` · 2026-12-04 13:23:35Z

```
$ corto-go --help
uso: corto <comando> [argumentos]

comandos:
  agregar <url>     guarda la URL y escribe su código
  listar            escribe todos los enlaces
  abrir <codigo>    escribe la URL de ese código

el archivo es $CORTO_ARCHIVO (por defecto, enlaces.json)
$ corto-rs --help
Un acortador de enlaces

Usage: corto-rs <COMMAND>

Commands:
  agregar  Guarda la URL y escribe su código
  listar   Escribe todos los enlaces
  abrir    Escribe la URL de ese código
  help     Print this message or the help of the given subcommand(s)

Options:
  -h, --help  Print help

el archivo es $CORTO_ARCHIVO (por defecto, enlaces.json)
$ corto-go borrar x; echo "[codigo de salida: $?]"
uso: corto <comando> [argumentos]

comandos:
  agregar <url>     guarda la URL y escribe su código
  listar            escribe todos los enlaces
  abrir <codigo>    escribe la URL de ese código

el archivo es $CORTO_ARCHIVO (por defecto, enlaces.json)
[codigo de salida: 2]
$ corto-rs borrar x; echo "[codigo de salida: $?]"
error: unrecognized subcommand 'borrar'

  tip: a similar subcommand exists: 'abrir'

Usage: corto-rs <COMMAND>

For more information, try '--help'.
[codigo de salida: 2]
$ corto-rs agregar; echo "[codigo de salida: $?]"
error: the following required arguments were not provided:
  <URL>

Usage: corto-rs agregar <URL>

For more information, try '--help'.
[codigo de salida: 2]
$ corto-rs help agregar
Guarda la URL y escribe su código

Usage: corto-rs agregar <URL>

Arguments:
  <URL>  

Options:
  -h, --help  Print help
```

## parte1/05_tests

`parte1/05_tests/demo.sh` · código de salida `0` · 2026-12-04 13:23:35Z

```
$ cd go && go test -v ./... 2>&1 | grep -E "^(=== RUN|--- |ok|FAIL|PASS)"
=== RUN   TestCodigo
--- PASS: TestCodigo (0.00s)
=== RUN   TestValidar
--- PASS: TestValidar (0.00s)
PASS
ok  	corto	(cached)
$ cd rust && cargo test -q 2>&1 | grep -E "test result|running"
running 2 tests
test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
$ cd go && go vet ./... && echo "go vet: sin avisos"
go vet: sin avisos
$ cd rust && cargo clippy -q 2>&1 && echo "clippy: sin avisos"
clippy: sin avisos
$ wc -l go/*.go rust/src/*.rs
  45 go/almacen.go
  44 go/enlace.go
  29 go/enlace_test.go
  72 go/main.go
  26 rust/src/almacen.rs
  61 rust/src/enlace.rs
  61 rust/src/main.rs
 338 total
```
## parte2/01_las_rutas

`parte2/01_las_rutas/demo.sh` · código de salida `0` · 2026-12-04 13:30:19Z

```
$ sed -n "/dependencies/,\$p" rust/Cargo.toml
[dependencies]
anyhow = "1"
axum = "0.8"
clap = { version = "4", features = ["derive"] }
serde = { version = "1", features = ["derive"] }
serde_json = "1"
thiserror = "2"
tokio = { version = "1", features = ["full"] }
url = "2"

[dev-dependencies]
http-body-util = "0.1"
tower = { version = "0.5", features = ["util"] }
$ cd rust && cargo tree --prefix none -e normal | sort -u | wc -l
121
$ cat /tmp/go.log /tmp/rs.log
corto: escuchando en :8081
corto: escuchando en :8082
$ curl -s localhost:8081/salud; curl -s localhost:8082/salud
ok
ok
$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8081/no/existe
404
$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8082/no/existe
404
$ curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8081/enlaces
405
$ curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8082/enlaces
405
```

## parte2/02_crear

`parte2/02_crear/demo.sh` · código de salida `0` · 2026-12-04 13:30:19Z

```
# puerto 8081
$ curl -si localhost:8081/enlaces -d '{"url":"https://go.dev"}' | grep -E 'HTTP|Location|^\{'
HTTP/1.1 201 Created
Location: /ZRA12Rz
{"codigo":"ZRA12Rz","url":"https://go.dev"}
$ curl -s -w ' %{http_code}\n' localhost:8081/enlaces -d '{"url":"https://go.dev"}'
{"codigo":"ZRA12Rz","url":"https://go.dev"}
 200
$ curl -s -w ' %{http_code}\n' localhost:8081/enlaces -d '{"url":"ftp://go.dev"}'
{"error":"la URL tiene que empezar por http:// o https://"}
 422
$ curl -s -w ' %{http_code}\n' localhost:8081/enlaces -d '{"url":'
{"error":"JSON inválido"}
 400
$ curl -s -w ' %{http_code}\n' localhost:8081/enlaces -d "{\"url\":\"https://x.com/$(head -c 5000 /dev/zero | tr '\0' a)\"}"
{"error":"el cuerpo pasa de 4096 bytes"}
 413
# puerto 8082
$ curl -si localhost:8082/enlaces -d '{"url":"https://go.dev"}' | grep -E 'HTTP|Location|^\{'
HTTP/1.1 201 Created
{"codigo":"ZRA12Rz","url":"https://go.dev"}
$ curl -s -w ' %{http_code}\n' localhost:8082/enlaces -d '{"url":"https://go.dev"}'
{"codigo":"ZRA12Rz","url":"https://go.dev"}
 200
$ curl -s -w ' %{http_code}\n' localhost:8082/enlaces -d '{"url":"ftp://go.dev"}'
{"error":"la URL tiene que empezar por http:// o https://"}
 422
$ curl -s -w ' %{http_code}\n' localhost:8082/enlaces -d '{"url":'
{"error":"JSON inválido"}
 400
$ curl -s -w ' %{http_code}\n' localhost:8082/enlaces -d "{\"url\":\"https://x.com/$(head -c 5000 /dev/zero | tr '\0' a)\"}"
{"error":"el cuerpo pasa de 4096 bytes"}
 413
# las respuestas, comparadas
$ diff <(curl -s localhost:8081/enlaces -d '{"url":"https://docs.rs"}') <(curl -s localhost:8082/enlaces -d '{"url":"https://docs.rs"}') && echo iguales
iguales
```

## parte2/03_leer_y_redirigir

`parte2/03_leer_y_redirigir/demo.sh` · código de salida `0` · 2026-12-04 13:30:19Z

```
$ curl -s localhost:8081/enlaces | jq -c ".[]"
{"codigo":"CLYAKSq","url":"https://www.rust-lang.org"}
{"codigo":"ZRA12Rz","url":"https://go.dev"}
{"codigo":"kydmnAV","url":"https://docs.rs"}
{"codigo":"n8POYGC","url":"https://pkg.go.dev"}
$ diff <(curl -s localhost:8081/enlaces) <(curl -s localhost:8082/enlaces) && echo iguales
iguales
$ curl -s localhost:8081/enlaces/ZRA12Rz; curl -s localhost:8082/enlaces/ZRA12Rz
{"codigo":"ZRA12Rz","url":"https://go.dev"}
{"codigo":"ZRA12Rz","url":"https://go.dev"}
$ curl -si localhost:8081/ZRA12Rz | grep -E "HTTP|Location|Content-Length"
HTTP/1.1 302 Found
Location: https://go.dev
Content-Length: 37
$ curl -si localhost:8082/ZRA12Rz | grep -E "HTTP|location|content-length"
HTTP/1.1 302 Found
location: https://go.dev
content-length: 0
$ curl -s localhost:8081/ZRA12Rz
<a href="https://go.dev">Found</a>.

$ curl -s -w " %{http_code}\n" localhost:8081/NOEXIST; curl -s -w " %{http_code}\n" localhost:8082/NOEXIST
{"error":"no existe el código NOEXIST"}
 404
{"error":"no existe el código NOEXIST"}
 404
```

## parte2/04_estado_compartido

`parte2/04_estado_compartido/demo.sh` · código de salida `0` · 2026-12-04 13:30:19Z

```
# 2.000 POST a la vez (50 en paralelo), con 1.000 URLs distintas, a cada servidor
$ cat /tmp/urls.txt | xargs -P 50 -I{} curl -s -o /dev/null -w '%{http_code}\n' localhost:8081/enlaces -d '{"url":"{}"}' | sort | uniq -c
   1000 200
   1000 201
$ curl -s localhost:8081/enlaces | jq length
1000
$ cat /tmp/urls.txt | xargs -P 50 -I{} curl -s -o /dev/null -w '%{http_code}\n' localhost:8082/enlaces -d '{"url":"{}"}' | sort | uniq -c
   1000 200
   1000 201
$ curl -s localhost:8082/enlaces | jq length
1000
$ diff <(curl -s localhost:8081/enlaces) <(curl -s localhost:8082/enlaces) && echo iguales
iguales
```

## parte2/05_apagado

`parte2/05_apagado/demo.sh` · código de salida `0` · 2026-12-04 13:30:19Z

```
$ kill -TERM $(cat /tmp/go.pid) $(cat /tmp/rs.pid); sleep 1; cat /tmp/go.log; echo ---; cat /tmp/rs.log
corto: escuchando en :8081
corto: apagando
---
corto: escuchando en :8082
corto: apagando
$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8081/salud; curl -s -o /dev/null -w "%{http_code}\n" localhost:8082/salud
000
000
```

## parte2/06_tests

`parte2/06_tests/demo.sh` · código de salida `0` · 2026-12-04 13:30:19Z

```
$ cd go && go test -v -run TestCrearYRedirigir ./... 2>&1 | grep -E "^(=== RUN|--- |ok|FAIL)"
=== RUN   TestCrearYRedirigir
--- PASS: TestCrearYRedirigir (0.00s)
ok  	corto	(cached)
$ cd go && go test -race ./... 2>&1
ok  	corto	(cached)
$ cd rust && cargo test -q 2>&1 | grep -E "test result|running"
running 3 tests
test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
$ cd go && go vet ./... && echo "go vet: sin avisos"
go vet: sin avisos
$ cd rust && cargo clippy -q 2>&1 && echo "clippy: sin avisos"
clippy: sin avisos
$ wc -l go/*.go rust/src/*.rs
   45 go/almacen.go
  132 go/api.go
   32 go/api_test.go
   44 go/enlace.go
   29 go/enlace_test.go
   80 go/main.go
   26 rust/src/almacen.rs
  128 rust/src/api.rs
   61 rust/src/enlace.rs
   70 rust/src/main.rs
  647 total
$ ls -l /usr/local/bin/corto-go /usr/local/bin/corto-rs | awk "{print \$5, \$9}"
9942161 /usr/local/bin/corto-go
3150904 /usr/local/bin/corto-rs
```
## parte3/01_redis_como_almacen

`parte3/01_redis_como_almacen/demo.sh` · código de salida `0` · 2026-12-04 13:42:31Z

```
$ cd go && grep -A3 "^require" go.mod | head -3; go list -m all | wc -l
require github.com/redis/go-redis/v9 v9.24.1

require (
11
$ cd rust && grep redis Cargo.toml; cargo tree --prefix none -e normal | sort -u | wc -l
redis = { version = "1.8.3", features = ["tokio-comp"] }
139
$ redis-cli -h gl-crg-redis -n 1 hgetall corto:enlaces
ZRA12Rz
https://go.dev
CLYAKSq
https://www.rust-lang.org
kydmnAV
https://docs.rs
$ diff <(rgo hgetall corto:enlaces | paste - - | sort) <(rrs hgetall corto:enlaces | paste - - | sort) && echo iguales
iguales
# el servidor se reinicia y los enlaces siguen ahí
$ curl -s localhost:8081/enlaces | jq length; curl -s localhost:8082/enlaces | jq length
3
3
# y si Redis no está
$ REDIS_URL=redis://no-existe:6379 CORTO_PUERTO=8083 corto-go servir; echo "[codigo de salida: $?]"
error: redis: context deadline exceeded
[codigo de salida: 1]
$ REDIS_URL=redis://no-existe:6379 CORTO_PUERTO=8084 corto-rs servir; echo "[codigo de salida: $?]"
error: timed out: timed out
[codigo de salida: 1]
```

## parte3/02_encolar_visitas

`parte3/02_encolar_visitas/demo.sh` · código de salida `0` · 2026-12-04 13:42:31Z

```
$ for i in 1 2 3; do curl -s -o /dev/null -w "%{http_code} " localhost:8081/ZRA12Rz; done; echo
302 302 302 
$ for i in 1 2 3; do curl -s -o /dev/null -w "%{http_code} " localhost:8082/ZRA12Rz; done; echo
302 302 302 
$ redis-cli -h gl-crg-redis -n 1 lrange corto:visitas 0 -1
{"codigo":"ZRA12Rz"}
{"codigo":"ZRA12Rz"}
{"codigo":"ZRA12Rz"}
$ redis-cli -h gl-crg-redis -n 2 lrange corto:visitas 0 -1
{"codigo":"ZRA12Rz"}
{"codigo":"ZRA12Rz"}
{"codigo":"ZRA12Rz"}
$ curl -s localhost:8081/enlaces/ZRA12Rz; curl -s localhost:8082/enlaces/ZRA12Rz
{"codigo":"ZRA12Rz","url":"https://go.dev","visitas":0}
{"codigo":"ZRA12Rz","url":"https://go.dev","visitas":0}
```

## parte3/03_el_worker

`parte3/03_el_worker/demo.sh` · código de salida `0` · 2026-12-04 13:42:31Z

```
# 4.000 visitas a cada servidor (1.000 por enlace), 20 a la vez, sin workers todavía
$ redis-cli -h gl-crg-redis -n 1 llen corto:visitas; redis-cli -h gl-crg-redis -n 2 llen corto:visitas
4000
4000
# arranco los dos workers
$ redis-cli -h gl-crg-redis -n 1 hgetall corto:conteo | paste - - | sort
CLYAKSq	1000
ZRA12Rz	1000
kydmnAV	1000
n8POYGC	1000
$ redis-cli -h gl-crg-redis -n 2 hgetall corto:conteo | paste - - | sort
CLYAKSq	1000
ZRA12Rz	1000
kydmnAV	1000
n8POYGC	1000
$ curl -s localhost:8081/enlaces/ZRA12Rz; curl -s localhost:8082/enlaces/ZRA12Rz
{"codigo":"ZRA12Rz","url":"https://go.dev","visitas":1000}
{"codigo":"ZRA12Rz","url":"https://go.dev","visitas":1000}
$ cat /tmp/wgo.log; cat /tmp/wrs.log
worker: esperando trabajos en corto:visitas
worker: apagando: 4000 procesados, 0 fallidos
worker: esperando trabajos en corto:visitas
worker: apagando: 4000 procesados, 0 fallidos
# el límite de espera del crate redis: 500 ms por defecto, menos que el BRPOP de 1 s
$ REDIS_URL=$REDIS_RS CORTO_REDIS_ESPERA_MS=500 timeout 5 corto-rs worker; echo "[codigo de salida: $?]"
worker: esperando trabajos en corto:visitas
error: timed out: timed out
[codigo de salida: 1]
```

## parte3/04_trabajos_rotos

`parte3/04_trabajos_rotos/demo.sh` · código de salida `0` · 2026-12-04 13:42:31Z

```
$ for n in 1 2; do redis-cli -h gl-crg-redis -n $n lpush corto:visitas "{\"codigo\":\"ZRA12Rz\"}" "no es json" "{\"codigo\":\"\"}" "{\"codigo\":\"ZRA12Rz\"}" > /dev/null; done; echo 4 trabajos en cada cola
4 trabajos en cada cola
$ cat /tmp/wgo.log; cat /tmp/wrs.log
worker: esperando trabajos en corto:visitas
worker: apagando: 2 procesados, 2 fallidos
worker: esperando trabajos en corto:visitas
worker: apagando: 2 procesados, 2 fallidos
$ redis-cli -h gl-crg-redis -n 1 lrange corto:fallidas 0 -1
{"codigo":""}
no es json
$ redis-cli -h gl-crg-redis -n 2 lrange corto:fallidas 0 -1
{"codigo":""}
no es json
$ redis-cli -h gl-crg-redis -n 1 hget corto:conteo ZRA12Rz; redis-cli -h gl-crg-redis -n 2 hget corto:conteo ZRA12Rz
2
2
```

## parte3/05_apagar_sin_perder

`parte3/05_apagar_sin_perder/demo.sh` · código de salida `0` · 2026-12-04 13:42:31Z

```
# 200.000 visitas en cada cola, cargadas directo en Redis
$ redis-cli -h gl-crg-redis -n 1 llen corto:visitas; redis-cli -h gl-crg-redis -n 2 llen corto:visitas
200000
200000
# arranco los workers y les mando SIGTERM a los 2 segundos
$ kill -TERM $(cat /tmp/wgo.pid) $(cat /tmp/wrs.pid); sleep 1.5; cat /tmp/wgo.log; cat /tmp/wrs.log
worker: esperando trabajos en corto:visitas
worker: apagando: 16025 procesados, 0 fallidos
worker: esperando trabajos en corto:visitas
worker: apagando: 10875 procesados, 0 fallidos
# lo que queda en la cola, más lo contado, tiene que dar 200.000 en cada uno
$ echo $(( $(redis-cli -h gl-crg-redis -n 1 llen corto:visitas) + $(redis-cli -h gl-crg-redis -n 1 hget corto:conteo ZRA12Rz) ))
200000
$ echo $(( $(redis-cli -h gl-crg-redis -n 2 llen corto:visitas) + $(redis-cli -h gl-crg-redis -n 2 hget corto:conteo ZRA12Rz) ))
200000
# vuelvo a arrancarlos: terminan lo que quedó
$ redis-cli -h gl-crg-redis -n 1 hget corto:conteo ZRA12Rz; redis-cli -h gl-crg-redis -n 2 hget corto:conteo ZRA12Rz
200000
200000
```

## parte3/06_tests

`parte3/06_tests/demo.sh` · código de salida `0` · 2026-12-04 13:42:31Z

```
$ cd go && go test -v -run TestProcesar ./... 2>&1 | grep -E "^(=== RUN|--- |ok|FAIL)"
=== RUN   TestProcesar
--- PASS: TestProcesar (0.00s)
ok  	corto	(cached)
$ cd rust && cargo test -q 2>&1 | grep -E "test result|running"
running 3 tests
test result: ok. 3 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
$ cd go && go vet ./... && echo "go vet: sin avisos"
go vet: sin avisos
$ cd rust && cargo clippy -q 2>&1 && echo "clippy: sin avisos"
clippy: sin avisos
$ wc -l go/api.go go/worker.go rust/src/api.rs rust/src/worker.rs
  180 go/api.go
   66 go/worker.go
  159 rust/src/api.rs
   66 rust/src/worker.rs
  471 total
$ ls -l /usr/local/bin/corto-go /usr/local/bin/corto-rs | awk "{print \$5, \$9}"
14170858 /usr/local/bin/corto-go
4154984 /usr/local/bin/corto-rs
```
## parte4/01_binario_estatico

`parte4/01_binario_estatico/demo.sh` · código de salida `0` · 2026-12-04 13:57:10Z

```
# Go, como en las partes 1 a 3
$ cd go && go build -o corto . && ls -l corto | awk "{print \$5, \"bytes\"}" && ldd corto | head -3
14170858 bytes
	linux-vdso.so.1 (0x000077691eb7c000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x000077691e979000)
	/lib64/ld-linux-x86-64.so.2 (0x000077691eb7e000)
# Go, estático y sin símbolos
$ cd go && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o corto-chico . && ls -l corto-chico | awk "{print \$5, \"bytes\"}" && ldd corto-chico
9744544 bytes
	not a dynamic executable
# Rust, como en las partes 1 a 3 (--release sin más)
$ cd rust-parte3 && CARGO_TARGET_DIR=/cache/target/c2_parte3 cargo build -q --release && ls -l /cache/target/c2_parte3/release/corto | awk "{print \$5, \"bytes\"}" && ldd /cache/target/c2_parte3/release/corto | head -4
4154984 bytes
	linux-vdso.so.1 (0x0000786bad83d000)
	libgcc_s.so.1 => /lib/x86_64-linux-gnu/libgcc_s.so.1 (0x0000786bad801000)
	libm.so.6 => /lib/x86_64-linux-gnu/libm.so.6 (0x0000786bad711000)
	libc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x0000786bad20c000)
# Rust con el perfil nuevo: strip, lto y codegen-units = 1
$ sed -n "/profile.release/,\$p" rust/Cargo.toml
[profile.release]
strip = true
lto = true
codegen-units = 1
$ cd rust && cargo build -q --release && ls -l $CARGO_TARGET_DIR/release/corto | awk "{print \$5, \"bytes\"}"
2195008 bytes
# Rust estático: target musl
$ cd rust && cargo build -q --release --target x86_64-unknown-linux-musl && ls -l $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto | awk "{print \$5, \"bytes\"}" && ldd $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto
2331552 bytes
	statically linked
$ file go/corto-chico $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto | sed "s#/cache/target/c2_parte4/#target/#" | tr , "\n" | grep -E "ELF|static"
go/corto-chico:                                                  ELF 64-bit LSB executable
 statically linked
target/x86_64-unknown-linux-musl/release/corto: ELF 64-bit LSB pie executable
 static-pie linked
```

## parte4/02_imagenes

`parte4/02_imagenes/demo.py` · código de salida `0` · 2026-12-04 13:57:10Z

```
# ingenua Go
$ docker build -f go/Dockerfile.ingenua -t gl-crg-ingenua-go:1 go
(construida en 23 s)
# ingenua Rust
$ docker build -f rust/Dockerfile.ingenua -t gl-crg-ingenua-rs:1 rust
(construida en 49 s)
# scratch Go
$ docker build -f go/Dockerfile -t gl-crg-corto-go:1 go
(construida en 29 s)
# scratch Rust
$ docker build -f rust/Dockerfile -t gl-crg-corto-rs:1 rust
(construida en 50 s)
# los tamaños: DISK USAGE es lo que ocupa en el disco; CONTENT SIZE, lo que se baja del registro (comprimido)
$ docker images --filter "reference=gl-crg-ingenua-*" --filter "reference=gl-crg-corto-*"
IMAGE                 ID             DISK USAGE   CONTENT SIZE   EXTRA
gl-crg-corto-go:1     1a287e30d63f       13.6MB         3.84MB        
gl-crg-corto-rs:1     30e45cee4e2b       3.48MB         1.15MB        
gl-crg-ingenua-go:1   a97765d37c51       1.64GB          377MB        
gl-crg-ingenua-rs:1   6bdf5630a22d       2.81GB          714MB        
# qué hay dentro de la imagen buena
$ docker history --format "{{.Size}}	{{.CreatedBy}}" gl-crg-corto-rs:1
0B	/bin/sh -c #(nop)  CMD ["servir"]
0B	/bin/sh -c #(nop)  ENTRYPOINT ["/corto"]
0B	/bin/sh -c #(nop)  EXPOSE 8080
0B	/bin/sh -c #(nop)  USER 65534:65534
2.34MB	/bin/sh -c #(nop) COPY file:3bfd0cdc5bf66720…
$ docker run --rm gl-crg-corto-go:1 --help
uso: corto <comando> [argumentos]

comandos:
  agregar <url>     guarda la URL y escribe su código
  listar            escribe todos los enlaces
  abrir <codigo>    escribe la URL de ese código
  servir            levanta la API HTTP en $CORTO_PUERTO (por defecto, 8080)
  worker            cuenta las visitas que deja la API en la cola de Redis

el archivo es $CORTO_ARCHIVO (por defecto, enlaces.json); la API y el worker usan $REDIS_URL
$ docker run --rm --entrypoint sh gl-crg-corto-rs:1
docker: Error response from daemon: failed to create task for container: failed to create shim task: OCI runtime create failed: runc create failed: unable to start container process: error during container init: exec: "sh": executable file not found in $PATH

Run 'docker run --help' for more information
$ docker image inspect -f "{{.Config.User}}" gl-crg-corto-rs:1
65534:65534
# las ingenuas ya se midieron: se borran por su nombre
$ docker rmi gl-crg-ingenua-go:1 gl-crg-ingenua-rs:1
```

## parte4/03_contenedores

`parte4/03_contenedores/demo.py` · código de salida `0` · 2026-12-04 13:57:10Z

```
$ docker run -d --rm --name gl-crg-api-go --network gl-crg --cpus 1 --memory 256m -e REDIS_URL=redis://gl-crg-redis:6379/1 gl-crg-corto-go:1
$ docker run -d --rm --name gl-crg-worker-go --network gl-crg --cpus 1 --memory 256m -e REDIS_URL=redis://gl-crg-redis:6379/1 gl-crg-corto-go:1 worker
$ docker run -d --rm --name gl-crg-api-rs --network gl-crg --cpus 1 --memory 256m -e REDIS_URL=redis://gl-crg-redis:6379/2 gl-crg-corto-rs:1
$ docker run -d --rm --name gl-crg-worker-rs --network gl-crg --cpus 1 --memory 256m -e REDIS_URL=redis://gl-crg-redis:6379/2 gl-crg-corto-rs:1 worker
$ docker ps --format "{{.Names}}	{{.Image}}	{{.Status}}"
gl-crg-worker-rs	gl-crg-corto-rs:1	Up 2 seconds
gl-crg-api-rs	gl-crg-corto-rs:1	Up 2 seconds
gl-crg-worker-go	gl-crg-corto-go:1	Up 2 seconds
gl-crg-api-go	gl-crg-corto-go:1	Up 2 seconds
$ docker run --rm --network gl-crg gl-crg-constructor:1 bash -c '(un POST y 100 visitas a cada API)'
{"codigo":"ZRA12Rz","url":"https://go.dev"}
{"codigo":"ZRA12Rz","url":"https://go.dev"}
{"codigo":"ZRA12Rz","url":"https://go.dev","visitas":100}
{"codigo":"ZRA12Rz","url":"https://go.dev","visitas":100}
$ docker stats --no-stream --format "{{.Name}}	{{.MemUsage}}" gl-crg-api-go ...
gl-crg-api-go	2.41MiB / 256MiB
gl-crg-worker-go	2.105MiB / 256MiB
gl-crg-api-rs	672KiB / 256MiB
gl-crg-worker-rs	840KiB / 256MiB
$ docker logs gl-crg-worker-rs
worker: esperando trabajos en corto:visitas
$ docker stop gl-crg-api-go gl-crg-api-rs gl-crg-worker-go gl-crg-worker-rs
```
## parte5/01_binario_lineas_y_compilacion

`parte5/01_binario_lineas_y_compilacion/demo.sh` · código de salida `0` · 2026-12-04 14:23:38Z

```
# líneas de código: sin vacías, sin comentarios y sin tests
$ ls go/*.go rust/src/*.rs
go/almacen.go
go/api.go
go/enlace.go
go/enlace_test.go
go/main.go
go/worker.go
go/worker_test.go
rust/src/almacen.rs
rust/src/api.rs
rust/src/enlace.rs
rust/src/main.rs
rust/src/worker.rs
$ lineas_go   (los .go sin _test.go, sin vacías ni //)
370
$ lineas_rs   (los .rs hasta #[cfg(test)], sin vacías ni //)
328
# compilación limpia, dos veces cada una: sin caché de compilación, con las dependencias ya bajadas
# corrida 1
$ cd go && export GOCACHE=$(mktemp -d) && /usr/bin/time -f "%e s" env CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o corto . 2>&1 | tail -1
11.34 s
$ cd rust && export CARGO_TARGET_DIR=$(mktemp -d) && /usr/bin/time -f "%e s" cargo build -q --release --target x86_64-unknown-linux-musl 2>&1 | tail -1
24.04 s
# corrida 2
$ cd go && export GOCACHE=$(mktemp -d) && /usr/bin/time -f "%e s" env CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o corto . 2>&1 | tail -1
10.48 s
$ cd rust && export CARGO_TARGET_DIR=$(mktemp -d) && /usr/bin/time -f "%e s" cargo build -q --release --target x86_64-unknown-linux-musl 2>&1 | tail -1
24.22 s
# el binario final de cada uno (el que va en la imagen)
$ cd go && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o corto . && ls -l corto | awk "{print \$5, \"bytes\"}"
9744544 bytes
$ cd rust && cargo build -q --release --target x86_64-unknown-linux-musl && ls -l $CARGO_TARGET_DIR/x86_64-unknown-linux-musl/release/corto | awk "{print \$5, \"bytes\"}"
2335648 bytes
```

## parte5/02_la_api_medida

`parte5/02_la_api_medida/demo.py` · código de salida `0` · 2026-12-04 14:23:38Z

```
# ¿LLEGARON LOS DOS AL MISMO ESTADO? Los mismos 4 enlaces en cada base, y las mismas respuestas
Go    ok | {"codigo":"ZRA12Rz","url":"https://go.dev","visitas":0} | 29c633fa64ccc9228f127cbc06bf217969b29e8ff5d677c39d445b1a671e9ed0  -
Rust  ok | {"codigo":"ZRA12Rz","url":"https://go.dev","visitas":0} | 29c633fa64ccc9228f127cbc06bf217969b29e8ff5d677c39d445b1a671e9ed0  -
mismas respuestas: se puede medir

# hey -c 16 -z 10s desde otro contenedor (--cpus 4); cada servidor solo, con --cpus 2 --memory 1g
# corrida 1
Go    /salud                89.118 pet/s · p50 0.10 ms · p99 0.40 ms · 891.200 respuestas 200 · memoria 11.25MiB
Go    /enlaces/ZRA12Rz      77.253 pet/s · p50 0.20 ms · p99 0.60 ms · 772.545 respuestas 200 · memoria 10.9MiB
Rust  /salud                86.150 pet/s · p50 0.10 ms · p99 0.30 ms · 861.557 respuestas 200 · memoria 5.789MiB
Rust  /enlaces/ZRA12Rz      58.867 pet/s · p50 0.20 ms · p99 0.60 ms · 588.701 respuestas 200 · memoria 4.785MiB
# corrida 2
Go    /salud                88.141 pet/s · p50 0.10 ms · p99 0.40 ms · 884.162 respuestas 200 · memoria 11.26MiB
Go    /enlaces/ZRA12Rz      78.235 pet/s · p50 0.20 ms · p99 0.60 ms · 782.428 respuestas 200 · memoria 11.09MiB
Rust  /salud                87.836 pet/s · p50 0.10 ms · p99 0.30 ms · 881.048 respuestas 200 · memoria 4.496MiB
Rust  /enlaces/ZRA12Rz      59.222 pet/s · p50 0.20 ms · p99 0.60 ms · 592.279 respuestas 200 · memoria 4.012MiB

# ¿coinciden las dos corridas? (diferencia de pet/s entre la 1 y la 2)
Go    /salud              1.1 %  coinciden
Go    /enlaces/ZRA12Rz    1.3 %  coinciden
Rust  /salud              1.9 %  coinciden
Rust  /enlaces/ZRA12Rz    0.6 %  coinciden
```

## parte5/03_el_worker_medido

`parte5/03_el_worker_medido/demo.py` · código de salida `0` · 2026-12-04 14:23:38Z

```
# 200.000 trabajos en la cola; el worker solo. con --cpus 2 --memory 1g
# corrida 1
Go     17.67 s ·   11.319 trabajos/s · contados 200.000 · memoria 9.719MiB
Rust   28.15 s ·    7.104 trabajos/s · contados 200.000 · memoria 4.836MiB
# corrida 2
Go     17.65 s ·   11.330 trabajos/s · contados 200.000 · memoria 8.934MiB
Rust   27.95 s ·    7.155 trabajos/s · contados 200.000 · memoria 4.324MiB
```

## parte5/04_por_que_perdio_rust

`parte5/04_por_que_perdio_rust/demo.py` · código de salida `0` · 2026-12-04 14:23:38Z

```
# 1 · la API de Rust con 1, 4 y 16 conexiones a Redis (GET /enlaces/ZRA12Rz)
# corrida 1
CORTO_REDIS_CONEXIONES=1      56.930 pet/s · p50 0.30 ms · p99 0.60 ms · memoria 4.43MiB
CORTO_REDIS_CONEXIONES=4      68.568 pet/s · p50 0.20 ms · p99 0.40 ms · memoria 4.457MiB
CORTO_REDIS_CONEXIONES=16     71.389 pet/s · p50 0.20 ms · p99 0.40 ms · memoria 5.109MiB
# corrida 2
CORTO_REDIS_CONEXIONES=1      60.370 pet/s · p50 0.20 ms · p99 0.60 ms · memoria 4.258MiB
CORTO_REDIS_CONEXIONES=4      67.690 pet/s · p50 0.20 ms · p99 0.50 ms · memoria 4.672MiB
CORTO_REDIS_CONEXIONES=16     70.901 pet/s · p50 0.20 ms · p99 0.40 ms · memoria 5.547MiB

# 2 · el worker de Rust con el runtime de varios hilos y con el de uno (200.000 trabajos)
# corrida 1
varios hilos (por defecto)   27.56 s ·    7.256 trabajos/s · memoria 4.254MiB
un hilo                      14.45 s ·   13.845 trabajos/s · memoria 2.836MiB
# corrida 2
varios hilos (por defecto)   27.25 s ·    7.341 trabajos/s · memoria 4.113MiB
un hilo                      14.51 s ·   13.788 trabajos/s · memoria 3.758MiB
```
