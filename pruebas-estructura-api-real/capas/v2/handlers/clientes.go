package handlers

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
