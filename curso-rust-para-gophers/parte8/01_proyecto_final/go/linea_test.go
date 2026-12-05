package main

import (
	"errors"
	"testing"
)

func TestParsear(t *testing.T) {
	l, err := Parsear(1, "10.0.0.1 GET /api/ventas 200 42ms")
	if err != nil || l.Ruta != "/api/ventas" || l.Estado != 200 || l.Ms != 42 {
		t.Fatalf("Parsear = %+v, %v", l, err)
	}
	casos := []struct {
		linea, motivo string
	}{
		{"linea cortada", "2 campos, quiero 5"},
		{"10.0.0.1 GET /up OK 1ms", "estado no numérico: OK"},
		{"10.0.0.1 GET /up 200 rapido", "duración no numérica: rapido"},
	}
	for _, c := range casos {
		_, err := Parsear(7, c.linea)
		var el *ErrLinea
		if !errors.As(err, &el) || el.Num != 7 || el.Motivo != c.motivo {
			t.Errorf("Parsear(%q) = %v; quiero %q", c.linea, err, c.motivo)
		}
	}
}
