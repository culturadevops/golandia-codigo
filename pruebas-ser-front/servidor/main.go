// servidor — golandia 1024, «Alpine.js, htmx 4 o Datastar con Go». El MISMO backend net/http para las tres páginas:
//
//	/alpine/    Alpine.js 3.17.6: el servidor manda JSON y Alpine pinta en el navegador (x-for).
//	/htmx/      htmx 4.0.2: el servidor manda fragmentos de HTML y htmx los coloca.
//	/datastar/  Datastar 1.0.5 + datastar-go v1.2.2: el servidor manda eventos SSE que parchean el DOM.
//
// Las tres hacen lo mismo: un buscador en vivo sobre 1.000 paquetes (los 20 primeros que contienen el texto, y el total) y una
// lista de tareas (agregar una y ver la lista entera). Mismo HTML de resultado en las tres, con data-q en #resultados para que
// el banco sepa cuándo terminó cada búsqueda. Las librerías se sirven desde /js/ tal cual vienen (sin comprimir, igual para todas).
// POST /reset vacía las tareas. GET /api/buscar sirve también de referencia para comprobar que las tres muestran lo mismo.
package main

import (
	"encoding/json"
	"fmt"
	"html"
	"log"
	"net/http"
	"os"
	"strings"
	"sync"

	"github.com/starfederation/datastar-go/datastar"
)

var palabras = []string{"http", "json", "sql", "cache", "cola", "log", "auth", "grpc", "kafka", "redis", "s3", "csv",
	"yaml", "toml", "cron", "smtp", "jwt", "oauth", "mqtt", "nats", "pdf", "zip", "tar", "ssh", "dns", "tls", "otel", "k8s",
	"docker", "git", "regex", "uuid", "bcrypt", "argon", "webp", "png", "svg", "markdown", "html", "xml"}
var sufijos = []string{"cliente", "servidor", "util", "kit", "lite", "fast", "pool", "proxy", "router", "parser", "mock",
	"test", "cli", "sdk", "core", "x", "go", "plus", "tools", "bridge", "sync", "stream", "store", "watch", "gen"}

type Paquete struct {
	Nombre    string `json:"nombre"`
	Estrellas int    `json:"estrellas"`
}

var paquetes []Paquete

func init() {
	for i := 0; i < 1000; i++ {
		p := palabras[i%len(palabras)]
		s := sufijos[(i*7)%len(sufijos)]
		paquetes = append(paquetes, Paquete{Nombre: fmt.Sprintf("%s-%s-%03d", p, s, i), Estrellas: (i*7919)%5000 + 10})
	}
}

// buscar: los 20 primeros (en orden de la lista) cuyo nombre contiene q, y el total.
func buscar(q string) ([]Paquete, int) {
	q = strings.ToLower(strings.TrimSpace(q))
	var r []Paquete
	total := 0
	for _, p := range paquetes {
		if strings.Contains(p.Nombre, q) {
			total++
			if len(r) < 20 {
				r = append(r, p)
			}
		}
	}
	return r, total
}

var (
	mu      sync.Mutex
	tareas  []string
	maxTxt  = 80
	estatic = "/srv/estatico"
)

func agregar(t string) []string {
	t = strings.TrimSpace(t)
	if len(t) > maxTxt {
		t = t[:maxTxt]
	}
	mu.Lock()
	defer mu.Unlock()
	if t != "" {
		tareas = append(tareas, t)
	}
	return append([]string(nil), tareas...)
}

func listaTareas() []string {
	mu.Lock()
	defer mu.Unlock()
	return append([]string(nil), tareas...)
}

// El MISMO HTML de resultados para htmx y Datastar (Alpine pinta el equivalente con x-for).
func htmlResultados(q string) string {
	r, total := buscar(q)
	var b strings.Builder
	fmt.Fprintf(&b, `<div id="resultados" data-q="%s"><p class="total">%d paquetes</p><ul>`, html.EscapeString(q), total)
	for _, p := range r {
		fmt.Fprintf(&b, `<li>%s <span>★ %d</span></li>`, html.EscapeString(p.Nombre), p.Estrellas)
	}
	b.WriteString(`</ul></div>`)
	return b.String()
}

func htmlTareas(ts []string) string {
	var b strings.Builder
	fmt.Fprintf(&b, `<ol id="tareas" data-n="%d">`, len(ts))
	for _, t := range ts {
		fmt.Fprintf(&b, `<li>%s</li>`, html.EscapeString(t))
	}
	b.WriteString(`</ol>`)
	return b.String()
}

func main() {
	m := http.NewServeMux()
	m.Handle("GET /js/", http.StripPrefix("/js/", http.FileServer(http.Dir(estatic+"/js"))))
	for _, pag := range []string{"alpine", "htmx", "datastar"} {
		archivo := estatic + "/" + pag + ".html"
		m.HandleFunc("GET /"+pag+"/{$}", func(w http.ResponseWriter, r *http.Request) {
			w.Header().Set("Cache-Control", "no-store")
			http.ServeFile(w, r, archivo)
		})
	}
	m.HandleFunc("POST /reset", func(w http.ResponseWriter, r *http.Request) {
		mu.Lock()
		tareas = nil
		mu.Unlock()
		w.WriteHeader(http.StatusNoContent)
	})

	// ── Alpine: JSON ──
	m.HandleFunc("GET /api/buscar", func(w http.ResponseWriter, r *http.Request) {
		q := r.URL.Query().Get("q")
		res, total := buscar(q)
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(map[string]any{"q": q, "total": total, "paquetes": res})
	})
	m.HandleFunc("POST /api/tareas", func(w http.ResponseWriter, r *http.Request) {
		var in struct {
			Texto string `json:"texto"`
		}
		if err := json.NewDecoder(r.Body).Decode(&in); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		w.Header().Set("Content-Type", "application/json")
		json.NewEncoder(w).Encode(agregar(in.Texto))
	})

	// ── htmx: fragmentos de HTML ──
	m.HandleFunc("GET /htmx/buscar", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		fmt.Fprint(w, htmlResultados(r.URL.Query().Get("q")))
	})
	m.HandleFunc("POST /htmx/tareas", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		fmt.Fprint(w, htmlTareas(agregar(r.FormValue("texto"))))
	})

	// ── Datastar: SSE con datastar-go ──
	m.HandleFunc("GET /datastar/buscar", func(w http.ResponseWriter, r *http.Request) {
		var s struct {
			Q string `json:"q"`
		}
		if err := datastar.ReadSignals(r, &s); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		datastar.NewSSE(w, r).PatchElements(htmlResultados(s.Q))
	})
	m.HandleFunc("POST /datastar/tareas", func(w http.ResponseWriter, r *http.Request) {
		var s struct {
			Texto string `json:"texto"`
		}
		if err := datastar.ReadSignals(r, &s); err != nil {
			http.Error(w, err.Error(), http.StatusBadRequest)
			return
		}
		sse := datastar.NewSSE(w, r)
		sse.PatchElements(htmlTareas(agregar(s.Texto)))
		sse.MarshalAndPatchSignals(map[string]any{"texto": ""})
	})

	addr := ":8080"
	if a := os.Getenv("ADDR"); a != "" {
		addr = a
	}
	log.Printf("servidor en %s", addr)
	log.Fatal(http.ListenAndServe(addr, m))
}
