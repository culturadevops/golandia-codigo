// net/http de la biblioteca estándar: la referencia, con el mismo endpoint.
package main

import (
	"encoding/json"
	"fmt"
	"net/http"
	"strconv"
	"sync/atomic"
)

type Usuario struct {
	ID     int    `json:"id"`
	Nombre string `json:"nombre"`
	Email  string `json:"email"`
	Edad   int    `json:"edad"`
}

var (
	usuarios   [1000]Usuario
	peticiones atomic.Uint64
)

func init() {
	for i := range usuarios {
		usuarios[i] = Usuario{ID: i + 1, Nombre: fmt.Sprintf("Usuario %d", i+1),
			Email: fmt.Sprintf("usuario%d@ejemplo.com", i+1), Edad: 18 + i%60}
	}
}

func responder(w http.ResponseWriter, codigo int, v any) {
	b, _ := json.Marshal(v)
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(codigo)
	w.Write(b)
}

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /contador", func(w http.ResponseWriter, r *http.Request) {
		responder(w, 200, map[string]uint64{"peticiones": peticiones.Add(1)})
	})
	mux.HandleFunc("GET /usuarios/{id}", func(w http.ResponseWriter, r *http.Request) {
		peticiones.Add(1)
		id, err := strconv.Atoi(r.PathValue("id"))
		if err != nil {
			responder(w, 400, map[string]string{"error": "Bad Request"})
			return
		}
		if id < 1 || id > len(usuarios) {
			responder(w, 404, map[string]string{"error": "Not Found"})
			return
		}
		responder(w, 200, usuarios[id-1])
	})
	http.ListenAndServe(":8080", mux)
}
