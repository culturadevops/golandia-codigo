# SALIDA — Golang error handling: best practices (golandia)

> Corrida del 2026-11-28 12:06. Salida literal de correr.sh dentro de golang:1.27.

```
$ go version
go version go1.27.4 linux/amd64
$ go vet ./...
(sin avisos)

# 01-contexto
$ go run ./01-contexto
mal:  error al cargar: error al abrir: open /etc/tienda/config.yaml: no such file or directory
bien: arrancar en "produccion": leer configuración: open /etc/tienda/produccion.yaml: no such file or directory

# 02-comparar
$ go run ./02-comparar
err:                         reservar teclado: sin stock
err.Error() == "sin stock":  false
err == ErrSinStock:          false
errors.Is(err, ErrSinStock): true

oculto:                      reservar teclado: sin stock
errors.Is(oculto, ErrSinStock): false
errors.Unwrap(oculto) == nil:   true

# 03-centinela-y-tipo
$ go run ./03-centinela-y-tipo
buscar pedido 42: no encontrado → errors.Is: true
errors.As     → campo: total · motivo: debe ser mayor que cero
errors.AsType → campo: total
AsType sobre un no encontrado: false

# 04-join
$ go run ./04-join
nombre vacío
correo sin @
edad negativa
---
Is nombre vacío: true
Is edad negativa: true
validar(bien) == nil: true

guardar pedido: tiempo agotado (y al deshacer: correo sin @)
Is timeout: true · Is correo: true
errors.Unwrap(doble) == nil: true

# 05-una-vez
$ go run ./05-una-vez
— registrar y devolver en cada capa:
consultar: conexión rechazada
servicio: conexión rechazada
handler: conexión rechazada
— envolver y registrar una vez, arriba:
GET /pedidos: listar pedidos del cliente 7: consultar pedidos: conexión rechazada

# 06-defer-close
$ go run ./06-defer-close
guardarMal: <nil>
guardar:    close: no queda espacio en el dispositivo
archivo real en /tmp: <nil>
archivo real en ruta imposible: open /no/existe/pedido.txt: no such file or directory

# 07-panic-goroutine
$ go build -o p7 ./07-panic-goroutine && ./p7 tumba; echo "salida: $?"
panic: assignment to entry in nil map

goroutine 21 [running]:
main.trabajo(...)
salida: 2
$ ./p7 salva
ok: 1 → 2
ok: 2 → 4
error: trabajo 3: panic: assignment to entry in nil map
ok: 4 → 8
el programa sigue vivo

# 08-frontera-http
$ go run ./08-frontera-http
GET /pedidos/7 → 200 "pedido 7: 1000\n"
GET /pedidos/404 → 404 "pedido no encontrado\n"
GET /pedidos/0 → 400 "revisa el campo id\n"
GET /pedidos/99: buscar pedido 99: consultar postgres en 10.0.3.12:5432: conexión rechazada
GET /pedidos/99 → 500 "error interno\n"
[net/http] http: panic serving 127.0.0.1:43566: runtime error: invalid memory address or nil pointer dereference
[net/http] http: panic serving 127.0.0.1:43582: runtime error: invalid memory address or nil pointer dereference
GET /pedidos/panic → el cliente recibe: Get "http://127.0.0.1:35087/pedidos/panic": EOF
GET /pedidos/7 → 200 "pedido 7: 1000\n"
```
