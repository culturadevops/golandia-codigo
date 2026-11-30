// fasthttp a pelo (sin Fiber): el mismo endpoint que el de http.zig. fasthttp no trae enrutador: la ruta se mira a mano.
package main

import (
	"encoding/json"
	"fmt"
	"strconv"
	"strings"
	"sync/atomic"

	"github.com/valyala/fasthttp"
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

func responder(ctx *fasthttp.RequestCtx, codigo int, v any) {
	b, _ := json.Marshal(v)
	ctx.SetStatusCode(codigo)
	ctx.SetContentType("application/json")
	ctx.SetBody(b)
}

func manejar(ctx *fasthttp.RequestCtx) {
	ruta := string(ctx.Path())
	switch {
	case ctx.IsGet() && ruta == "/contador":
		responder(ctx, 200, map[string]uint64{"peticiones": peticiones.Add(1)})
	case ctx.IsGet() && strings.HasPrefix(ruta, "/usuarios/"):
		peticiones.Add(1)
		id, err := strconv.Atoi(ruta[len("/usuarios/"):])
		if err != nil {
			responder(ctx, 400, map[string]string{"error": "Bad Request"})
			return
		}
		if id < 1 || id > len(usuarios) {
			responder(ctx, 404, map[string]string{"error": "Not Found"})
			return
		}
		responder(ctx, 200, usuarios[id-1])
	default:
		responder(ctx, 404, map[string]string{"error": "Not Found"})
	}
}

func main() {
	fasthttp.ListenAndServe(":8080", manejar)
}
