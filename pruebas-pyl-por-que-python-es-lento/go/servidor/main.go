// servidor — net/http + pgx. Las mismas 4 rutas que py/servidor.py:
//
//	/salud  /espera (select pg_sleep(0.02))  /fila/{id}  /calcula (trabajo(0, 20000))
package main

import (
	"context"
	"encoding/json"
	"log"
	"net/http"
	"os"
	"strconv"

	"github.com/jackc/pgx/v5/pgxpool"
)

//go:noinline
func trabajo(desde, hasta int) int {
	s := 0
	for i := desde; i < hasta; i++ {
		s += i * i % 7
	}
	return s
}

func main() {
	cfg, err := pgxpool.ParseConfig(os.Getenv("DSN"))
	if err != nil {
		log.Fatal(err)
	}
	pool := 16
	if p, err := strconv.Atoi(os.Getenv("POOL")); err == nil {
		pool = p
	}
	cfg.MinConns, cfg.MaxConns = int32(pool), int32(pool)
	db, err := pgxpool.NewWithConfig(context.Background(), cfg)
	if err != nil {
		log.Fatal(err)
	}
	js := func(w http.ResponseWriter, v any) {
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(v)
	}
	http.HandleFunc("GET /salud", func(w http.ResponseWriter, r *http.Request) { js(w, map[string]bool{"ok": true}) })
	http.HandleFunc("GET /espera", func(w http.ResponseWriter, r *http.Request) {
		if _, err := db.Exec(r.Context(), "select pg_sleep(0.02)"); err != nil {
			http.Error(w, err.Error(), 500)
			return
		}
		js(w, map[string]bool{"ok": true})
	})
	http.HandleFunc("GET /fila/{id}", func(w http.ResponseWriter, r *http.Request) {
		id, err := strconv.Atoi(r.PathValue("id"))
		if err != nil {
			http.Error(w, "id", 422)
			return
		}
		var f struct {
			ID     int    `json:"id"`
			Nombre string `json:"nombre"`
			Precio string `json:"precio"`
		}
		err = db.QueryRow(r.Context(), "select id, nombre, precio::text from productos where id = $1", id).Scan(&f.ID, &f.Nombre, &f.Precio)
		if err != nil {
			http.Error(w, err.Error(), 500)
			return
		}
		js(w, f)
	})
	http.HandleFunc("GET /calcula", func(w http.ResponseWriter, r *http.Request) { js(w, map[string]int{"s": trabajo(0, 20000)}) })
	log.Fatal(http.ListenAndServe(":8080", nil))
}
