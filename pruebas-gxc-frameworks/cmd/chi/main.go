// chi v5: un enrutador sobre net/http. Los manejadores son los de la biblioteca estándar.
package main

import (
	"encoding/json"
	"net/http"

	"banco/comun"

	"github.com/go-chi/chi/v5"
)

func escribir(w http.ResponseWriter, codigo int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(codigo)
	json.NewEncoder(w).Encode(v)
}

func middleware(siguiente http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		comun.Contar()
		w.Header().Set("X-Banco", "chi")
		siguiente.ServeHTTP(w, r)
	})
}

func main() {
	r := chi.NewRouter()
	r.Use(middleware)
	r.Get("/salud", func(w http.ResponseWriter, r *http.Request) {
		escribir(w, 200, map[string]bool{"ok": true})
	})
	r.Get("/usuarios/{id}", func(w http.ResponseWriter, r *http.Request) {
		u, codigo := comun.Buscar(chi.URLParam(r, "id"))
		if codigo != 200 {
			escribir(w, codigo, comun.Error{Error: http.StatusText(codigo)})
			return
		}
		escribir(w, 200, u)
	})
	r.Get("/usuarios", func(w http.ResponseWriter, r *http.Request) {
		escribir(w, 200, comun.Lista(r.URL.Query().Get("limite")))
	})
	r.Post("/usuarios", func(w http.ResponseWriter, r *http.Request) {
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
	r.Get("/contador", func(w http.ResponseWriter, r *http.Request) {
		escribir(w, 200, comun.Peticiones())
	})
	http.ListenAndServe(":8080", r)
}
