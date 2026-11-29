package handlers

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
