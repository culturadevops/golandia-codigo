package pedidos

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
