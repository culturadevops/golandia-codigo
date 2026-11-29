#!/bin/bash
# Dentro de golang:1.27: la misma API en dos estructuras (por capas y por funcionalidad), compilada, probada,
# y el mismo cambio («10 % de descuento desde el cuarto pedido») medido con git en las dos.
set -u
apt-get -qq update >/dev/null 2>&1; apt-get -qq install -y tree >/dev/null 2>&1
git config --global user.email banco@local; git config --global user.name banco; git config --global init.defaultBranch main
rm -rf /w && mkdir -p /w && cp -r /t/capas /t/funcion /t/contar /w/
(cd /w/contar && go mod init contar >/dev/null 2>&1 && go build -o /usr/local/bin/contar .) || { echo "FALLO contar"; exit 1; }
echo '$ go version'; go version

for e in capas funcion; do
  echo; echo "# 1 · $e: la API v1"
  cd /w/$e/v1
  echo '$ tree'; tree --noreport
  echo '$ go build ./... && go vet ./...'; go build ./... && go vet ./... && echo "(sin errores)"
  echo '$ go test ./...'; go test ./... 2>&1 | sed -E 's/\t[0-9.]+s$//'
  echo "\$ go list -f '{{.ImportPath}} -> {{join .Imports \" \"}}' ./...   # solo lo del módulo"
  go list -f '{{.ImportPath}} -> {{join .Imports " "}}' ./... | sed -E 's/ (context|encoding\/json|errors|fmt|io|log|net|net\/http|os|os\/signal|sync)\b//g'
  echo '$ contar .   # identificadores de primer nivel y campos, sin main ni tests'; contar .
done

for e in capas funcion; do
  echo; echo "# 2 · $e: el cambio — 10 % de descuento desde el cuarto pedido del cliente"
  rm -rf /w/repo-$e && cp -r /w/$e/v1 /w/repo-$e && cd /w/repo-$e
  git init -q && git add -A && git commit -qm v1
  cp -r /w/$e/v2/. .
  echo '$ git diff --stat'; git diff --stat
  echo '$ git diff --dirstat=files,0'; git diff --dirstat=files,0
  echo '$ go build ./... && go test ./...'; go build ./... && go test ./... 2>&1 | sed -E 's/\t[0-9.]+s$//'
  echo '$ contar .'; contar .
done

echo; echo "# 3 · funcion v2 en marcha: un cliente y cuatro pedidos"
cd /w/funcion/v2
go build -o /tmp/api ./cmd/api
DIRECCION=127.0.0.1:8080 /tmp/api & PID=$!
sleep 0.5
echo "\$ curl -s -X POST localhost:8080/clientes -d '{\"nombre\":\"Ana\"}'"
curl -s -X POST localhost:8080/clientes -d '{"nombre":"Ana"}'
for i in 1 2 3 4; do
  echo "\$ curl -s -X POST localhost:8080/pedidos -d '{\"cliente_id\":1,\"total\":1000}'"
  curl -s -X POST localhost:8080/pedidos -d '{"cliente_id":1,"total":1000}'
done
echo "\$ curl -s -X POST localhost:8080/pedidos -d '{\"cliente_id\":7,\"total\":1000}'"
curl -s -X POST localhost:8080/pedidos -d '{"cliente_id":7,"total":1000}'
kill $PID; wait $PID 2>/dev/null

echo; echo "# 4 · main.go como run(): el test que arranca la aplicación entera"
echo '$ go test -race -run TestRunDePuntaAPunta -v ./cmd/api'
go test -race -count=1 -run TestRunDePuntaAPunta -v ./cmd/api 2>&1 | sed -E 's/\([0-9.]+s\)//; s/\t[0-9.]+s$//'
echo '$ DIRECCION=127.0.0.1:80000 go run ./cmd/api; echo "salida: $?"'
DIRECCION=127.0.0.1:80000 go run ./cmd/api; echo "salida: $?"

echo; echo "# 5 · Por capas: ¿quién puede llamar a qué?"
cd /w/capas/v2
cat > /tmp/atajo.go <<'G'
package main

import (
	"fmt"

	"tienda/models"
	"tienda/repositories"
)

// Un handler cualquiera se salta el servicio y guarda un pedido de un cliente que no existe.
func main() {
	p := repositories.NewPedidosRepo().Guardar(models.Pedido{ClienteID: 99, Total: 1000})
	fmt.Printf("%+v\n", p)
}
G
mkdir -p cmd/atajo && cp /tmp/atajo.go cmd/atajo/main.go
echo '$ go run ./cmd/atajo   # se salta services: compila'; go run ./cmd/atajo
cd /w/funcion/v2
mkdir -p cmd/atajo && cat > cmd/atajo/main.go <<'G'
package main

import (
	"fmt"

	"tienda/internal/pedidos"
)

func main() {
	l := pedidos.NuevoLibro(nil)
	p, err := l.crear(99, 1000)
	fmt.Println(p, err)
}
G
echo '$ go run ./cmd/atajo   # lo mismo por funcionalidad'; go run ./cmd/atajo 2>&1

echo; echo "# 6 · El mismo cambio con 10 pedidos a la vez (cliente con 2 pedidos previos; lo correcto: 9 con descuento)"
cd /w/capas/v2
mkdir -p cmd/carrera && cat > cmd/carrera/main.go <<'G'
package main

import (
	"fmt"
	"sync"

	"tienda/repositories"
	"tienda/services"
)

func main() {
	mal := 0
	for prueba := 0; prueba < 10000; prueba++ {
		clientes := repositories.NewClientesRepo()
		cli, _ := (&services.ClientesService{Repo: clientes}).Crear("Ana")
		s := &services.PedidosService{Pedidos: repositories.NewPedidosRepo(), Clientes: clientes}
		s.Crear(cli.ID, 1000)
		s.Crear(cli.ID, 1000)
		var wg sync.WaitGroup
		var mu sync.Mutex
		con := 0
		for i := 0; i < 10; i++ {
			wg.Go(func() {
				p, _ := s.Crear(cli.ID, 1000)
				if p.Descuento > 0 {
					mu.Lock()
					con++
					mu.Unlock()
				}
			})
		}
		wg.Wait()
		if con != 9 {
			mal++
		}
	}
	fmt.Println("por capas:", mal, "de 10000 pruebas dieron un número de descuentos distinto de 9")
}
G
echo '$ go run ./cmd/carrera'; go run ./cmd/carrera
cd /w/funcion/v2
cat > internal/pedidos/carrera_test.go <<'G'
package pedidos

import (
	"sync"
	"testing"
)

func TestCarrera(t *testing.T) {
	mal := 0
	for prueba := 0; prueba < 10000; prueba++ {
		l := NuevoLibro(clientesFalsos{1: true})
		l.crear(1, 1000)
		l.crear(1, 1000)
		var wg sync.WaitGroup
		var mu sync.Mutex
		con := 0
		for i := 0; i < 10; i++ {
			wg.Go(func() {
				p, _ := l.crear(1, 1000)
				if p.Descuento > 0 {
					mu.Lock()
					con++
					mu.Unlock()
				}
			})
		}
		wg.Wait()
		if con != 9 {
			mal++
		}
	}
	t.Logf("por funcionalidad: %d de 10000 pruebas dieron un número de descuentos distinto de 9", mal)
}
G
echo '$ go test -run TestCarrera -v ./internal/pedidos'; go test -count=1 -run TestCarrera -v ./internal/pedidos 2>&1 | sed -E 's/\([0-9.]+s\)//; s/	[0-9.]+s$//'
echo '$ go test -race -run TestCarrera ./internal/pedidos'; go test -race -count=1 -run TestCarrera ./internal/pedidos 2>&1 | sed -E 's/	[0-9.]+s$//'
exit 0
