package clientes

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
