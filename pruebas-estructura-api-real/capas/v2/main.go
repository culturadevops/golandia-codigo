package main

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
