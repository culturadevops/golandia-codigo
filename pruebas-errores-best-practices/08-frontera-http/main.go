// 08 · En la frontera (el handler) el error se traduce: código HTTP y un mensaje para el cliente; el detalle, al log.
// Y lo que hace net/http con un panic dentro de un handler.
package main

import (
	"errors"
	"fmt"
	"io"
	"log"
	"net"
	"net/http"
	"os"
)

var ErrNoEncontrado = errors.New("no encontrado")

type ValidacionError struct{ Campo string }

func (e *ValidacionError) Error() string { return "campo inválido: " + e.Campo }

func buscarPedido(id string) error {
	switch id {
	case "7":
		return nil
	case "0":
		return fmt.Errorf("buscar pedido %s: %w", id, &ValidacionError{Campo: "id"})
	case "404":
		return fmt.Errorf("buscar pedido %s: %w", id, ErrNoEncontrado)
	case "panic":
		var p *ValidacionError
		return errors.New(p.Campo) // panic: puntero nil
	}
	return fmt.Errorf("buscar pedido %s: consultar postgres en 10.0.3.12:5432: %w", id, errors.New("conexión rechazada"))
}

func responderError(w http.ResponseWriter, r *http.Request, err error) {
	switch {
	case errors.Is(err, ErrNoEncontrado):
		http.Error(w, "pedido no encontrado", http.StatusNotFound)
	default:
		if ev, ok := errors.AsType[*ValidacionError](err); ok {
			http.Error(w, "revisa el campo "+ev.Campo, http.StatusBadRequest)
			return
		}
		log.Printf("%s %s: %v", r.Method, r.URL.Path, err) // el detalle se queda en el servidor
		http.Error(w, "error interno", http.StatusInternalServerError)
	}
}

func main() {
	log.SetFlags(0)
	log.SetOutput(os.Stdout)
	mux := http.NewServeMux()
	mux.HandleFunc("GET /pedidos/{id}", func(w http.ResponseWriter, r *http.Request) {
		if err := buscarPedido(r.PathValue("id")); err != nil {
			responderError(w, r, err)
			return
		}
		fmt.Fprintln(w, "pedido 7: 1000")
	})
	ln, _ := net.Listen("tcp", "127.0.0.1:0")
	srv := &http.Server{Handler: mux, ErrorLog: log.New(os.Stdout, "[net/http] ", 0)}
	go srv.Serve(ln)
	base := "http://" + ln.Addr().String()
	for _, id := range []string{"7", "404", "0", "99", "panic", "7"} {
		resp, err := http.Get(base + "/pedidos/" + id)
		if err != nil {
			fmt.Printf("GET /pedidos/%s → el cliente recibe: %v\n", id, err)
			continue
		}
		b, _ := io.ReadAll(resp.Body)
		resp.Body.Close()
		fmt.Printf("GET /pedidos/%s → %d %q\n", id, resp.StatusCode, string(b))
	}
}
