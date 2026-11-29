package main

import (
	"database/sql"
	"encoding/json"
	"net/http"

	_ "github.com/jackc/pgx/v5/stdlib"
)

type Producto struct {
	ID     int64  `json:"id"`
	Nombre string `json:"nombre"`
	Precio int    `json:"precio"`
}

func main() {
	db, err := sql.Open("pgx", "postgres://tienda:tienda@127.0.0.1:5432/nethttp")
	if err != nil {
		panic(err)
	}
	db.Exec("CREATE TABLE IF NOT EXISTS productos (id SERIAL PRIMARY KEY, nombre TEXT NOT NULL, precio INTEGER NOT NULL)")
	http.HandleFunc("GET /productos", func(w http.ResponseWriter, r *http.Request) {
		filas, err := db.Query("SELECT id, nombre, precio FROM productos ORDER BY precio DESC")
		if err != nil {
			http.Error(w, err.Error(), 500)
			return
		}
		defer filas.Close()
		lista := []Producto{}
		for filas.Next() {
			var p Producto
			filas.Scan(&p.ID, &p.Nombre, &p.Precio)
			lista = append(lista, p)
		}
		json.NewEncoder(w).Encode(lista)
	})
	http.HandleFunc("POST /productos", func(w http.ResponseWriter, r *http.Request) {
		var p Producto
		if err := json.NewDecoder(r.Body).Decode(&p); err != nil {
			http.Error(w, err.Error(), 400)
			return
		}
		err := db.QueryRow("INSERT INTO productos (nombre, precio) VALUES ($1, $2) RETURNING id", p.Nombre, p.Precio).Scan(&p.ID)
		if err != nil {
			http.Error(w, err.Error(), 500)
			return
		}
		json.NewEncoder(w).Encode(p)
	})
	http.ListenAndServe(":3000", nil)
}
