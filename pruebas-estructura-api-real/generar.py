# -*- coding: utf-8 -*-
"""Genera las dos versiones (v1 y v2) de la misma API en dos estructuras: por capas y por funcionalidad.
v2 = v1 + «descuento del 10 % al cliente que ya tiene 3 pedidos o más». correr.sh las compila, las prueba y mide el cambio.
Uso: python generar.py   (reescribe capas/ y funcion/)"""
import os
import shutil

AQUI = os.path.dirname(os.path.abspath(__file__))

# ───────────────────────────── POR CAPAS ─────────────────────────────
CAPAS_V1 = {
    "go.mod": "module tienda\n\ngo 1.27\n",
    "models/cliente.go": """package models

type Cliente struct {
	ID     int    `json:"id"`
	Nombre string `json:"nombre"`
}
""",
    "models/pedido.go": """package models

type Pedido struct {
	ID        int `json:"id"`
	ClienteID int `json:"cliente_id"`
	Total     int `json:"total"`
}
""",
    "repositories/clientes.go": """package repositories

import (
	"sync"

	"tienda/models"
)

type ClientesRepo struct {
	mu       sync.Mutex
	clientes map[int]models.Cliente
}

func NewClientesRepo() *ClientesRepo {
	return &ClientesRepo{clientes: map[int]models.Cliente{}}
}

func (r *ClientesRepo) Guardar(c models.Cliente) models.Cliente {
	r.mu.Lock()
	defer r.mu.Unlock()
	c.ID = len(r.clientes) + 1
	r.clientes[c.ID] = c
	return c
}

func (r *ClientesRepo) Buscar(id int) (models.Cliente, bool) {
	r.mu.Lock()
	defer r.mu.Unlock()
	c, ok := r.clientes[id]
	return c, ok
}
""",
    "repositories/pedidos.go": """package repositories

import (
	"sync"

	"tienda/models"
)

type PedidosRepo struct {
	mu      sync.Mutex
	pedidos []models.Pedido
}

func NewPedidosRepo() *PedidosRepo {
	return &PedidosRepo{}
}

func (r *PedidosRepo) Guardar(p models.Pedido) models.Pedido {
	r.mu.Lock()
	defer r.mu.Unlock()
	p.ID = len(r.pedidos) + 1
	r.pedidos = append(r.pedidos, p)
	return p
}
""",
    "services/clientes.go": """package services

import (
	"errors"

	"tienda/models"
	"tienda/repositories"
)

var ErrNombreVacio = errors.New("el nombre no puede estar vacío")

type ClientesService struct {
	Repo *repositories.ClientesRepo
}

func (s *ClientesService) Crear(nombre string) (models.Cliente, error) {
	if nombre == "" {
		return models.Cliente{}, ErrNombreVacio
	}
	return s.Repo.Guardar(models.Cliente{Nombre: nombre}), nil
}
""",
    "services/pedidos.go": """package services

import (
	"errors"

	"tienda/models"
	"tienda/repositories"
)

var ErrClienteNoExiste = errors.New("el cliente no existe")

type PedidosService struct {
	Pedidos  *repositories.PedidosRepo
	Clientes *repositories.ClientesRepo
}

func (s *PedidosService) Crear(clienteID, total int) (models.Pedido, error) {
	if _, ok := s.Clientes.Buscar(clienteID); !ok {
		return models.Pedido{}, ErrClienteNoExiste
	}
	return s.Pedidos.Guardar(models.Pedido{ClienteID: clienteID, Total: total}), nil
}
""",
    "handlers/clientes.go": """package handlers

import (
	"encoding/json"
	"net/http"

	"tienda/services"
)

type ClientesHandler struct {
	Service *services.ClientesService
}

func (h *ClientesHandler) Crear(w http.ResponseWriter, r *http.Request) {
	var in struct {
		Nombre string `json:"nombre"`
	}
	json.NewDecoder(r.Body).Decode(&in)
	c, err := h.Service.Crear(in.Nombre)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	json.NewEncoder(w).Encode(c)
}
""",
    "handlers/pedidos.go": """package handlers

import (
	"encoding/json"
	"net/http"

	"tienda/services"
)

type PedidosHandler struct {
	Service *services.PedidosService
}

func (h *PedidosHandler) Crear(w http.ResponseWriter, r *http.Request) {
	var in struct {
		ClienteID int `json:"cliente_id"`
		Total     int `json:"total"`
	}
	json.NewDecoder(r.Body).Decode(&in)
	p, err := h.Service.Crear(in.ClienteID, in.Total)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	json.NewEncoder(w).Encode(p)
}
""",
    "main.go": """package main

import (
	"log"
	"net/http"

	"tienda/handlers"
	"tienda/repositories"
	"tienda/services"
)

func main() {
	clientesRepo := repositories.NewClientesRepo()
	pedidosRepo := repositories.NewPedidosRepo()
	clientes := &handlers.ClientesHandler{Service: &services.ClientesService{Repo: clientesRepo}}
	pedidos := &handlers.PedidosHandler{Service: &services.PedidosService{Pedidos: pedidosRepo, Clientes: clientesRepo}}

	mux := http.NewServeMux()
	mux.HandleFunc("POST /clientes", clientes.Crear)
	mux.HandleFunc("POST /pedidos", pedidos.Crear)
	log.Fatal(http.ListenAndServe(":8080", mux))
}
""",
}

CAPAS_V2 = dict(CAPAS_V1)
CAPAS_V2["models/pedido.go"] = """package models

type Pedido struct {
	ID        int `json:"id"`
	ClienteID int `json:"cliente_id"`
	Total     int `json:"total"`
	Descuento int `json:"descuento"`
}
"""
CAPAS_V2["repositories/pedidos.go"] = CAPAS_V1["repositories/pedidos.go"] + """
func (r *PedidosRepo) ContarDeCliente(clienteID int) int {
	r.mu.Lock()
	defer r.mu.Unlock()
	n := 0
	for _, p := range r.pedidos {
		if p.ClienteID == clienteID {
			n++
		}
	}
	return n
}
"""
CAPAS_V2["services/pedidos.go"] = """package services

import (
	"errors"

	"tienda/models"
	"tienda/repositories"
)

var ErrClienteNoExiste = errors.New("el cliente no existe")

type PedidosService struct {
	Pedidos  *repositories.PedidosRepo
	Clientes *repositories.ClientesRepo
}

func (s *PedidosService) Crear(clienteID, total int) (models.Pedido, error) {
	if _, ok := s.Clientes.Buscar(clienteID); !ok {
		return models.Pedido{}, ErrClienteNoExiste
	}
	p := models.Pedido{ClienteID: clienteID, Total: total}
	if s.Pedidos.ContarDeCliente(clienteID) >= 3 {
		p.Descuento = total / 10
		p.Total = total - p.Descuento
	}
	return s.Pedidos.Guardar(p), nil
}
"""

# El paquete de pruebas de v1 y v2 (el mismo test en las dos, con el descuento solo en v2)
CAPAS_TEST_V1 = {"services/pedidos_test.go": """package services

import (
	"testing"

	"tienda/repositories"
)

func TestPedidoDeClienteQueNoExiste(t *testing.T) {
	s := &PedidosService{Pedidos: repositories.NewPedidosRepo(), Clientes: repositories.NewClientesRepo()}
	if _, err := s.Crear(99, 100); err != ErrClienteNoExiste {
		t.Fatalf("err = %v", err)
	}
}
"""}
CAPAS_TEST_V2 = {"services/pedidos_test.go": CAPAS_TEST_V1["services/pedidos_test.go"] + """
func TestDescuentoAlCuartoPedido(t *testing.T) {
	clientes := repositories.NewClientesRepo()
	c := (&ClientesService{Repo: clientes}).Crear
	cli, _ := c("Ana")
	s := &PedidosService{Pedidos: repositories.NewPedidosRepo(), Clientes: clientes}
	for i := 0; i < 3; i++ {
		s.Crear(cli.ID, 1000)
	}
	p, _ := s.Crear(cli.ID, 1000)
	if p.Total != 900 || p.Descuento != 100 {
		t.Fatalf("cuarto pedido = %+v", p)
	}
}
"""}

# ─────────────────────────── POR FUNCIONALIDAD ───────────────────────────
FUNC_V1 = {
    "go.mod": "module tienda\n\ngo 1.27\n",
    "internal/clientes/clientes.go": """// Package clientes da de alta clientes y responde si existen.
package clientes

import (
	"errors"
	"sync"
)

var ErrNombreVacio = errors.New("el nombre no puede estar vacío")

type Cliente struct {
	ID     int    `json:"id"`
	Nombre string `json:"nombre"`
}

type Registro struct {
	mu       sync.Mutex
	clientes map[int]Cliente
}

func NuevoRegistro() *Registro {
	return &Registro{clientes: map[int]Cliente{}}
}

func (r *Registro) crear(nombre string) (Cliente, error) {
	if nombre == "" {
		return Cliente{}, ErrNombreVacio
	}
	r.mu.Lock()
	defer r.mu.Unlock()
	c := Cliente{ID: len(r.clientes) + 1, Nombre: nombre}
	r.clientes[c.ID] = c
	return c, nil
}

// Existe lo usan otros paquetes (pedidos) a través de una interfaz suya.
func (r *Registro) Existe(id int) bool {
	r.mu.Lock()
	defer r.mu.Unlock()
	_, ok := r.clientes[id]
	return ok
}
""",
    "internal/clientes/http.go": """package clientes

import (
	"encoding/json"
	"net/http"
)

func (r *Registro) Rutas(mux *http.ServeMux) {
	mux.HandleFunc("POST /clientes", r.crearHTTP)
}

func (r *Registro) crearHTTP(w http.ResponseWriter, req *http.Request) {
	var in struct {
		Nombre string `json:"nombre"`
	}
	json.NewDecoder(req.Body).Decode(&in)
	c, err := r.crear(in.Nombre)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	json.NewEncoder(w).Encode(c)
}
""",
    "internal/pedidos/pedidos.go": """// Package pedidos registra pedidos de clientes que existen.
package pedidos

import (
	"errors"
	"sync"
)

var ErrClienteNoExiste = errors.New("el cliente no existe")

// clientes es lo único que pedidos necesita saber de los clientes. La define quien la usa.
type clientes interface {
	Existe(id int) bool
}

type Pedido struct {
	ID        int `json:"id"`
	ClienteID int `json:"cliente_id"`
	Total     int `json:"total"`
}

type Libro struct {
	mu       sync.Mutex
	pedidos  []Pedido
	clientes clientes
}

func NuevoLibro(c clientes) *Libro {
	return &Libro{clientes: c}
}

func (l *Libro) crear(clienteID, total int) (Pedido, error) {
	if !l.clientes.Existe(clienteID) {
		return Pedido{}, ErrClienteNoExiste
	}
	l.mu.Lock()
	defer l.mu.Unlock()
	p := Pedido{ID: len(l.pedidos) + 1, ClienteID: clienteID, Total: total}
	l.pedidos = append(l.pedidos, p)
	return p, nil
}
""",
    "internal/pedidos/http.go": """package pedidos

import (
	"encoding/json"
	"net/http"
)

func (l *Libro) Rutas(mux *http.ServeMux) {
	mux.HandleFunc("POST /pedidos", l.crearHTTP)
}

func (l *Libro) crearHTTP(w http.ResponseWriter, req *http.Request) {
	var in struct {
		ClienteID int `json:"cliente_id"`
		Total     int `json:"total"`
	}
	json.NewDecoder(req.Body).Decode(&in)
	p, err := l.crear(in.ClienteID, in.Total)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	json.NewEncoder(w).Encode(p)
}
""",
    "internal/pedidos/pedidos_test.go": """package pedidos

import "testing"

type clientesFalsos map[int]bool

func (c clientesFalsos) Existe(id int) bool { return c[id] }

func TestPedidoDeClienteQueNoExiste(t *testing.T) {
	l := NuevoLibro(clientesFalsos{})
	if _, err := l.crear(99, 100); err != ErrClienteNoExiste {
		t.Fatalf("err = %v", err)
	}
}
""",
    "cmd/api/main.go": """package main

import (
	"context"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"os/signal"

	"tienda/internal/clientes"
	"tienda/internal/pedidos"
)

func main() {
	ctx, parar := signal.NotifyContext(context.Background(), os.Interrupt)
	defer parar()
	if err := run(ctx, os.Getenv, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

// run arma la aplicación y la sirve hasta que ctx se cancela. Es lo que prueban los tests.
func run(ctx context.Context, getenv func(string) string, salida io.Writer) error {
	dir := getenv("DIRECCION")
	if dir == "" {
		dir = "127.0.0.1:8080"
	}
	registro := clientes.NuevoRegistro()
	libro := pedidos.NuevoLibro(registro)

	mux := http.NewServeMux()
	registro.Rutas(mux)
	libro.Rutas(mux)

	ln, err := net.Listen("tcp", dir)
	if err != nil {
		return fmt.Errorf("escuchar en %s: %w", dir, err)
	}
	fmt.Fprintln(salida, "escuchando en", ln.Addr())
	srv := &http.Server{Handler: mux}
	go func() { <-ctx.Done(); srv.Close() }()
	if err := srv.Serve(ln); err != http.ErrServerClosed {
		return err
	}
	return nil
}
""",
    "cmd/api/main_test.go": """package main

import (
	"bytes"
	"context"
	"io"
	"net/http"
	"strings"
	"testing"
	"time"
)

func TestRunDePuntaAPunta(t *testing.T) {
	ctx, cancelar := context.WithCancel(context.Background())
	defer cancelar()
	env := map[string]string{"DIRECCION": "127.0.0.1:18080"}
	var salida bytes.Buffer
	go run(ctx, func(k string) string { return env[k] }, &salida)
	time.Sleep(200 * time.Millisecond)

	post := func(ruta, cuerpo string) string {
		r, err := http.Post("http://127.0.0.1:18080"+ruta, "application/json", strings.NewReader(cuerpo))
		if err != nil {
			t.Fatal(err)
		}
		defer r.Body.Close()
		b, _ := io.ReadAll(r.Body)
		return strings.TrimSpace(string(b))
	}
	if got := post("/clientes", `{"nombre":"Ana"}`); got != `{"id":1,"nombre":"Ana"}` {
		t.Fatalf("cliente = %s", got)
	}
	if got := post("/pedidos", `{"cliente_id":1,"total":1000}`); !strings.HasPrefix(got, `{"id":1,"cliente_id":1,"total":1000`) {
		t.Fatalf("pedido = %s", got)
	}
	if got := post("/pedidos", `{"cliente_id":7,"total":1000}`); got != "el cliente no existe" {
		t.Fatalf("pedido de cliente inexistente = %s", got)
	}
}
""",
}

FUNC_V2 = dict(FUNC_V1)
FUNC_V2["internal/pedidos/pedidos.go"] = """// Package pedidos registra pedidos de clientes que existen.
package pedidos

import (
	"errors"
	"sync"
)

var ErrClienteNoExiste = errors.New("el cliente no existe")

// clientes es lo único que pedidos necesita saber de los clientes. La define quien la usa.
type clientes interface {
	Existe(id int) bool
}

type Pedido struct {
	ID        int `json:"id"`
	ClienteID int `json:"cliente_id"`
	Total     int `json:"total"`
	Descuento int `json:"descuento"`
}

type Libro struct {
	mu       sync.Mutex
	pedidos  []Pedido
	clientes clientes
}

func NuevoLibro(c clientes) *Libro {
	return &Libro{clientes: c}
}

func (l *Libro) crear(clienteID, total int) (Pedido, error) {
	if !l.clientes.Existe(clienteID) {
		return Pedido{}, ErrClienteNoExiste
	}
	l.mu.Lock()
	defer l.mu.Unlock()
	p := Pedido{ID: len(l.pedidos) + 1, ClienteID: clienteID, Total: total}
	if l.contarDe(clienteID) >= 3 {
		p.Descuento = total / 10
		p.Total = total - p.Descuento
	}
	l.pedidos = append(l.pedidos, p)
	return p, nil
}

func (l *Libro) contarDe(clienteID int) int {
	n := 0
	for _, p := range l.pedidos {
		if p.ClienteID == clienteID {
			n++
		}
	}
	return n
}
"""
FUNC_V2["internal/pedidos/pedidos_test.go"] = FUNC_V1["internal/pedidos/pedidos_test.go"] + """
func TestDescuentoAlCuartoPedido(t *testing.T) {
	l := NuevoLibro(clientesFalsos{1: true})
	for i := 0; i < 3; i++ {
		l.crear(1, 1000)
	}
	p, _ := l.crear(1, 1000)
	if p.Total != 900 || p.Descuento != 100 {
		t.Fatalf("cuarto pedido = %+v", p)
	}
}
"""


def escribir(base, archivos):
    for ruta, texto in archivos.items():
        p = os.path.join(base, *ruta.split("/"))
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto)


for nombre in ("capas", "funcion"):
    shutil.rmtree(os.path.join(AQUI, nombre), ignore_errors=True)
escribir(os.path.join(AQUI, "capas", "v1"), {**CAPAS_V1, **CAPAS_TEST_V1})
escribir(os.path.join(AQUI, "capas", "v2"), {**CAPAS_V2, **CAPAS_TEST_V2})
escribir(os.path.join(AQUI, "funcion", "v1"), FUNC_V1)
escribir(os.path.join(AQUI, "funcion", "v2"), FUNC_V2)
print("ok")
