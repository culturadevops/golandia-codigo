// Package comun: lo que NO es del framework. Los cinco servidores usan exactamente este código para los datos,
// la validación y el contador; así sus main.go solo tienen rutas, middleware y manejadores.
package comun

import (
	"errors"
	"fmt"
	"strconv"
	"sync/atomic"

	"github.com/go-playground/validator/v10"
)

type Usuario struct {
	ID     int    `json:"id"`
	Nombre string `json:"nombre" validate:"required,min=2,max=50"`
	Email  string `json:"email" validate:"required,email"`
	Edad   int    `json:"edad" validate:"gte=18,lte=120"`
}

type Error struct {
	Error  string   `json:"error"`
	Campos []string `json:"campos,omitempty"`
}

var (
	usuarios   = make([]Usuario, 1000)
	siguiente  atomic.Int64
	peticiones atomic.Int64
	valida     = validator.New()
)

func init() {
	for i := range usuarios {
		usuarios[i] = Usuario{ID: i + 1, Nombre: fmt.Sprintf("Usuario %d", i+1),
			Email: fmt.Sprintf("usuario%d@ejemplo.com", i+1), Edad: 18 + i%60}
	}
	siguiente.Store(1000)
}

// Buscar: el usuario por id en texto (como llega en la ruta). 400 si no es un número, 404 si no existe.
func Buscar(id string) (Usuario, int) {
	n, err := strconv.Atoi(id)
	if err != nil {
		return Usuario{}, 400
	}
	if n < 1 || n > len(usuarios) {
		return Usuario{}, 404
	}
	return usuarios[n-1], 200
}

// Lista: los primeros n (entre 1 y 100; 10 si no viene o no es un número).
func Lista(limite string) []Usuario {
	n, err := strconv.Atoi(limite)
	if err != nil || n < 1 {
		n = 10
	}
	return usuarios[:min(n, 100)]
}

// Crear: valida y le da un id. No lo guarda, para que la memoria no crezca con la carga.
func Crear(u *Usuario) []string {
	if err := valida.Struct(u); err != nil {
		var ve validator.ValidationErrors
		if errors.As(err, &ve) {
			c := make([]string, len(ve))
			for i, e := range ve {
				c[i] = e.Field()
			}
			return c
		}
		return []string{"?"}
	}
	u.ID = int(siguiente.Add(1))
	return nil
}

// Contar: lo llama el middleware de cada servidor en cada petición.
func Contar() { peticiones.Add(1) }

func Peticiones() map[string]int64 { return map[string]int64{"peticiones": peticiones.Load()} }
