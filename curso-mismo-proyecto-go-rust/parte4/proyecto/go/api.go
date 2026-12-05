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
	"syscall"
	"time"

	"github.com/redis/go-redis/v9"
)

// Las claves de Redis. Los enlaces, la cola de visitas, el conteo y los trabajos que fallaron.
const (
	claveEnlaces  = "corto:enlaces"
	claveCola     = "corto:visitas"
	claveConteo   = "corto:conteo"
	claveFallidas = "corto:fallidas"
)

// Servidor ya no guarda nada: el estado vive en Redis, y lo comparten la API y el worker.
type Servidor struct {
	rdb *redis.Client
}

func conectar() (*redis.Client, error) {
	opt, err := redis.ParseURL(os.Getenv("REDIS_URL"))
	if err != nil {
		return nil, fmt.Errorf("REDIS_URL: %w", err)
	}
	rdb := redis.NewClient(opt)
	// go-redis conecta con la primera orden: un PING al arrancar para fallar ya, como la versión de Rust.
	ctx, cancelar := context.WithTimeout(context.Background(), 5*time.Second)
	defer cancelar()
	if err := rdb.Ping(ctx).Err(); err != nil {
		return nil, fmt.Errorf("redis: %w", err)
	}
	return rdb, nil
}

func (s *Servidor) Rutas() *http.ServeMux {
	mux := http.NewServeMux()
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
	nuevo, err := s.rdb.HSetNX(r.Context(), claveEnlaces, c, pedido.URL).Result()
	if err != nil {
		fallo(w, http.StatusInternalServerError, "redis: "+err.Error())
		return
	}
	estado := http.StatusOK
	if nuevo {
		estado = http.StatusCreated
	}
	w.Header().Set("Location", "/"+c)
	responder(w, estado, Enlace{c, pedido.URL})
}

func (s *Servidor) listar(w http.ResponseWriter, r *http.Request) {
	todos, err := s.rdb.HGetAll(r.Context(), claveEnlaces).Result()
	if err != nil {
		fallo(w, http.StatusInternalServerError, "redis: "+err.Error())
		return
	}
	lista := make([]Enlace, 0, len(todos))
	for c, u := range todos {
		lista = append(lista, Enlace{c, u})
	}
	slices.SortFunc(lista, func(a, b Enlace) int { return strings.Compare(a.Codigo, b.Codigo) })
	responder(w, http.StatusOK, lista)
}

// ver devuelve el enlace con sus visitas, que cuenta el worker.
func (s *Servidor) ver(w http.ResponseWriter, r *http.Request) {
	c := r.PathValue("codigo")
	u, err := s.rdb.HGet(r.Context(), claveEnlaces, c).Result()
	if errors.Is(err, redis.Nil) {
		fallo(w, http.StatusNotFound, "no existe el código "+c)
		return
	}
	if err != nil {
		fallo(w, http.StatusInternalServerError, "redis: "+err.Error())
		return
	}
	visitas, err := s.rdb.HGet(r.Context(), claveConteo, c).Int64()
	if err != nil && !errors.Is(err, redis.Nil) {
		fallo(w, http.StatusInternalServerError, "redis: "+err.Error())
		return
	}
	responder(w, http.StatusOK, struct {
		Codigo  string `json:"codigo"`
		URL     string `json:"url"`
		Visitas int64  `json:"visitas"`
	}{c, u, visitas})
}

// redirigir responde ya, y deja la visita en la cola: contarla es trabajo del worker.
func (s *Servidor) redirigir(w http.ResponseWriter, r *http.Request) {
	c := r.PathValue("codigo")
	u, err := s.rdb.HGet(r.Context(), claveEnlaces, c).Result()
	if errors.Is(err, redis.Nil) {
		fallo(w, http.StatusNotFound, "no existe el código "+c)
		return
	}
	if err != nil {
		fallo(w, http.StatusInternalServerError, "redis: "+err.Error())
		return
	}
	trabajo, _ := json.Marshal(Visita{Codigo: c})
	if err := s.rdb.LPush(r.Context(), claveCola, trabajo).Err(); err != nil {
		fallo(w, http.StatusInternalServerError, "redis: "+err.Error())
		return
	}
	http.Redirect(w, r, u, http.StatusFound)
}

// Servir escucha en :puerto hasta recibir SIGTERM o Ctrl+C, y entonces termina las peticiones en curso.
func Servir(puerto string) error {
	rdb, err := conectar()
	if err != nil {
		return err
	}
	s := &Servidor{rdb: rdb}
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
