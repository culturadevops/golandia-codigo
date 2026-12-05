package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"net/http"
	"os"
	"os/signal"
	"slices"
	"strings"
	"sync"
	"syscall"
	"time"
)

// Servidor guarda los enlaces en memoria. El candado y el mapa van separados: nada obliga a usarlo.
type Servidor struct {
	mu      sync.RWMutex
	enlaces map[string]string // código → URL
}

func (s *Servidor) Rutas() *http.ServeMux {
	mux := http.NewServeMux() // Go 1.22+: método y parámetros en el patrón
	mux.HandleFunc("GET /salud", func(w http.ResponseWriter, r *http.Request) { fmt.Fprintln(w, "ok") })
	mux.HandleFunc("POST /enlaces", s.crear)
	mux.HandleFunc("GET /enlaces", s.listar)
	mux.HandleFunc("GET /enlaces/{codigo}", s.ver)
	mux.HandleFunc("GET /{codigo}", s.redirigir)
	return mux
}

func responder(w http.ResponseWriter, estado int, v any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(estado)
	enc := json.NewEncoder(w)
	enc.SetEscapeHTML(false)
	enc.Encode(v)
}

func fallo(w http.ResponseWriter, estado int, msg string) {
	responder(w, estado, map[string]string{"error": msg})
}

func (s *Servidor) crear(w http.ResponseWriter, r *http.Request) {
	var pedido struct {
		URL string `json:"url"`
	}
	if err := json.NewDecoder(http.MaxBytesReader(w, r.Body, 4096)).Decode(&pedido); err != nil {
		var grande *http.MaxBytesError
		if errors.As(err, &grande) {
			fallo(w, http.StatusRequestEntityTooLarge, "el cuerpo pasa de 4096 bytes")
			return
		}
		fallo(w, http.StatusBadRequest, "JSON inválido")
		return
	}
	if err := Validar(pedido.URL); err != nil {
		fallo(w, http.StatusUnprocessableEntity, err.Error())
		return
	}
	c := Codigo(pedido.URL)
	s.mu.Lock()
	_, existe := s.enlaces[c]
	s.enlaces[c] = pedido.URL
	s.mu.Unlock()
	estado := http.StatusCreated
	if existe {
		estado = http.StatusOK
	}
	w.Header().Set("Location", "/"+c)
	responder(w, estado, Enlace{c, pedido.URL})
}

func (s *Servidor) listar(w http.ResponseWriter, r *http.Request) {
	s.mu.RLock()
	lista := make([]Enlace, 0, len(s.enlaces))
	for c, u := range s.enlaces {
		lista = append(lista, Enlace{c, u})
	}
	s.mu.RUnlock()
	slices.SortFunc(lista, func(a, b Enlace) int { return strings.Compare(a.Codigo, b.Codigo) })
	responder(w, http.StatusOK, lista)
}

func (s *Servidor) buscar(c string) (string, bool) {
	s.mu.RLock()
	defer s.mu.RUnlock()
	u, ok := s.enlaces[c]
	return u, ok
}

func (s *Servidor) ver(w http.ResponseWriter, r *http.Request) {
	c := r.PathValue("codigo")
	u, ok := s.buscar(c)
	if !ok {
		fallo(w, http.StatusNotFound, "no existe el código "+c)
		return
	}
	responder(w, http.StatusOK, Enlace{c, u})
}

func (s *Servidor) redirigir(w http.ResponseWriter, r *http.Request) {
	c := r.PathValue("codigo")
	u, ok := s.buscar(c)
	if !ok {
		fallo(w, http.StatusNotFound, "no existe el código "+c)
		return
	}
	http.Redirect(w, r, u, http.StatusFound)
}

// Servir escucha en :puerto hasta recibir SIGTERM o Ctrl+C, y entonces termina las peticiones en curso.
func Servir(puerto string) error {
	s := &Servidor{enlaces: map[string]string{}}
	srv := &http.Server{Addr: ":" + puerto, Handler: s.Rutas()}
	ctx, parar := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer parar()
	go func() {
		<-ctx.Done()
		fmt.Fprintln(os.Stderr, "corto: apagando")
		apagar, cancelar := context.WithTimeout(context.Background(), 5*time.Second)
		defer cancelar()
		srv.Shutdown(apagar)
	}()
	fmt.Fprintln(os.Stderr, "corto: escuchando en :"+puerto)
	if err := srv.ListenAndServe(); !errors.Is(err, http.ErrServerClosed) {
		return err
	}
	return nil
}
