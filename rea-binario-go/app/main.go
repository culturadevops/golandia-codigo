// Servidor de precios de DEMOSTRACIÓN. La «clave» es de mentira y está
// embebida A PROPÓSITO, para ver qué recupera una herramienta de ingeniería
// inversa. Nunca hagas esto con una clave de verdad.
package main

import (
	"fmt"
	"log"
	"net/http"
	"strconv"

	"tienda.golandia.test/precios/internal/cupones"
)

const claveAdmin = "gl_demo_NO_ES_REAL_7f3a9c2e51"

var urlPagos = "https://pagos.interno.golandia.test/v1/cobrar"

func autorizado(r *http.Request) bool {
	return r.Header.Get("X-Clave") == claveAdmin
}

func manejarPrecio(w http.ResponseWriter, r *http.Request) {
	total, err := strconv.Atoi(r.URL.Query().Get("total"))
	if err != nil {
		http.Error(w, "total inválido", http.StatusBadRequest)
		return
	}
	fmt.Fprintf(w, "%d\n", cupones.Descuento(total, r.URL.Query().Get("cupon")))
}

func manejarAdmin(w http.ResponseWriter, r *http.Request) {
	if !autorizado(r) {
		http.Error(w, "prohibido", http.StatusForbidden)
		return
	}
	fmt.Fprintf(w, "pagos en %s\n", urlPagos)
}

func main() {
	http.HandleFunc("/precio", manejarPrecio)
	http.HandleFunc("/admin", manejarAdmin)
	log.Println("tienda escuchando en :8080")
	log.Fatal(http.ListenAndServe(":8080", nil))
}
