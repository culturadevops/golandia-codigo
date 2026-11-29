# SALIDA — Golang project structure: la misma API por capas y por funcionalidad (golandia)

> Corrida del 2026-11-28 11:53. Salida literal de correr.sh dentro de golang:1.27.

```
$ go version
go version go1.27.4 linux/amd64

# 1 · capas: la API v1
$ tree
.
|-- go.mod
|-- handlers
|   |-- clientes.go
|   `-- pedidos.go
|-- main.go
|-- models
|   |-- cliente.go
|   `-- pedido.go
|-- repositories
|   |-- clientes.go
|   `-- pedidos.go
`-- services
    |-- clientes.go
    |-- pedidos.go
    `-- pedidos_test.go
$ go build ./... && go vet ./...
(sin errores)
$ go test ./...
?   	tienda	[no test files]
?   	tienda/handlers	[no test files]
?   	tienda/models	[no test files]
?   	tienda/repositories	[no test files]
ok  	tienda/services
$ go list -f '{{.ImportPath}} -> {{join .Imports " "}}' ./...   # solo lo del módulo
tienda -> tienda/handlers tienda/repositories tienda/services
tienda/handlers -> tienda/services
tienda/models -> 
tienda/repositories -> tienda/models
tienda/services -> tienda/models tienda/repositories
$ contar .   # identificadores de primer nivel y campos, sin main ni tests
handlers               exportados  6 · sin exportar  0
models                 exportados  7 · sin exportar  0
repositories           exportados  7 · sin exportar  4
services               exportados  9 · sin exportar  0
TOTAL                  exportados 29 · sin exportar  4

# 1 · funcion: la API v1
$ tree
.
|-- cmd
|   `-- api
|       |-- main.go
|       `-- main_test.go
|-- go.mod
`-- internal
    |-- clientes
    |   |-- clientes.go
    |   `-- http.go
    `-- pedidos
        |-- http.go
        |-- pedidos.go
        `-- pedidos_test.go
$ go build ./... && go vet ./...
(sin errores)
$ go test ./...
ok  	tienda/cmd/api
?   	tienda/internal/clientes	[no test files]
ok  	tienda/internal/pedidos
$ go list -f '{{.ImportPath}} -> {{join .Imports " "}}' ./...   # solo lo del módulo
tienda/cmd/api -> tienda/internal/clientes tienda/internal/pedidos
tienda/internal/clientes ->
tienda/internal/pedidos ->
$ contar .   # identificadores de primer nivel y campos, sin main ni tests
internal/clientes      exportados  8 · sin exportar  4
internal/pedidos       exportados  8 · sin exportar  6
TOTAL                  exportados 16 · sin exportar 10

# 2 · capas: el cambio — 10 % de descuento desde el cuarto pedido del cliente
$ git diff --stat
 models/pedido.go         |  1 +
 repositories/pedidos.go  | 12 ++++++++++++
 services/pedidos.go      |  7 ++++++-
 services/pedidos_test.go | 14 ++++++++++++++
 4 files changed, 33 insertions(+), 1 deletion(-)
$ git diff --dirstat=files,0
  25.0% models/
  25.0% repositories/
  50.0% services/
$ go build ./... && go test ./...
?   	tienda	[no test files]
?   	tienda/handlers	[no test files]
?   	tienda/models	[no test files]
?   	tienda/repositories	[no test files]
ok  	tienda/services
$ contar .
handlers               exportados  6 · sin exportar  0
models                 exportados  8 · sin exportar  0
repositories           exportados  8 · sin exportar  4
services               exportados  9 · sin exportar  0
TOTAL                  exportados 31 · sin exportar  4

# 2 · funcion: el cambio — 10 % de descuento desde el cuarto pedido del cliente
$ git diff --stat
 internal/pedidos/pedidos.go      | 15 +++++++++++++++
 internal/pedidos/pedidos_test.go | 11 +++++++++++
 2 files changed, 26 insertions(+)
$ git diff --dirstat=files,0
 100.0% internal/pedidos/
$ go build ./... && go test ./...
ok  	tienda/cmd/api
?   	tienda/internal/clientes	[no test files]
ok  	tienda/internal/pedidos
$ contar .
internal/clientes      exportados  8 · sin exportar  4
internal/pedidos       exportados  9 · sin exportar  7
TOTAL                  exportados 17 · sin exportar 11

# 3 · funcion v2 en marcha: un cliente y cuatro pedidos
escuchando en 127.0.0.1:8080
$ curl -s -X POST localhost:8080/clientes -d '{"nombre":"Ana"}'
{"id":1,"nombre":"Ana"}
$ curl -s -X POST localhost:8080/pedidos -d '{"cliente_id":1,"total":1000}'
{"id":1,"cliente_id":1,"total":1000,"descuento":0}
$ curl -s -X POST localhost:8080/pedidos -d '{"cliente_id":1,"total":1000}'
{"id":2,"cliente_id":1,"total":1000,"descuento":0}
$ curl -s -X POST localhost:8080/pedidos -d '{"cliente_id":1,"total":1000}'
{"id":3,"cliente_id":1,"total":1000,"descuento":0}
$ curl -s -X POST localhost:8080/pedidos -d '{"cliente_id":1,"total":1000}'
{"id":4,"cliente_id":1,"total":900,"descuento":100}
$ curl -s -X POST localhost:8080/pedidos -d '{"cliente_id":7,"total":1000}'
el cliente no existe

# 4 · main.go como run(): el test que arranca la aplicación entera
$ go test -race -run TestRunDePuntaAPunta -v ./cmd/api
=== RUN   TestRunDePuntaAPunta
--- PASS: TestRunDePuntaAPunta 
PASS
ok  	tienda/cmd/api
$ DIRECCION=127.0.0.1:80000 go run ./cmd/api; echo "salida: $?"
escuchar en 127.0.0.1:80000: listen tcp: address 80000: invalid port
exit status 1
salida: 1

# 5 · Por capas: ¿quién puede llamar a qué?
$ go run ./cmd/atajo   # se salta services: compila
{ID:1 ClienteID:99 Total:1000 Descuento:0}
$ go run ./cmd/atajo   # lo mismo por funcionalidad
# tienda/cmd/atajo
cmd/atajo/main.go:11:14: l.crear undefined (cannot refer to unexported method crear)

# 6 · El mismo cambio con 10 pedidos a la vez (cliente con 2 pedidos previos; lo correcto: 9 con descuento)
$ go run ./cmd/carrera
por capas: 5 de 10000 pruebas dieron un número de descuentos distinto de 9
$ go test -run TestCarrera -v ./internal/pedidos
=== RUN   TestCarrera
    carrera_test.go:32: por funcionalidad: 0 de 10000 pruebas dieron un número de descuentos distinto de 9
--- PASS: TestCarrera 
PASS
ok  	tienda/internal/pedidos
$ go test -race -run TestCarrera ./internal/pedidos
ok  	tienda/internal/pedidos
```
