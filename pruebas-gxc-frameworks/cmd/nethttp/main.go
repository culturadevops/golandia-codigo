// net/http de la biblioteca estándar (Go 1.22+: método y comodín en el patrón). La referencia.
package main

import (
	"encoding/json"
	"net/http"

	"banco/comun"
)

func escribir(w http.ResponseWriter, codigo int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(codigo)
	json.NewEncoder(w).Encode(v)
}

func middleware(siguiente http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		comun.Contar()
		w.Header().Set("X-Banco", "nethttp")
		siguiente.ServeHTTP(w, r)
	})
}

func main() {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /salud", func(w http.ResponseWriter, r *http.Request) {
		escribir(w, 200, map[string]bool{"ok": true})
	})
	mux.HandleFunc("GET /usuarios/{id}", func(w http.ResponseWriter, r *http.Request) {
		u, codigo := comun.Buscar(r.PathValue("id"))
		if codigo != 200 {
			escribir(w, codigo, comun.Error{Error: http.StatusText(codigo)})
			return
		}
		escribir(w, 200, u)
	})
	mux.HandleFunc("GET /usuarios", func(w http.ResponseWriter, r *http.Request) {
		escribir(w, 200, comun.Lista(r.URL.Query().Get("limite")))
	})
	mux.HandleFunc("POST /usuarios", func(w http.ResponseWriter, r *http.Request) {
		var u comun.Usuario
		if err := json.NewDecoder(r.Body).Decode(&u); err != nil {
			escribir(w, 400, comun.Error{Error: "json inválido"})
			return
		}
		if campos := comun.Crear(&u); campos != nil {
			escribir(w, 400, comun.Error{Error: "datos inválidos", Campos: campos})
			return
		}
		escribir(w, 201, u)
	})
	mux.HandleFunc("GET /contador", func(w http.ResponseWriter, r *http.Request) {
		escribir(w, 200, comun.Peticiones())
	})
	http.ListenAndServe(":8080", middleware(mux))
}
