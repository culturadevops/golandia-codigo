package numeros

import "testing"

func TestPromedio(t *testing.T) {
	casos := []struct {
		nombre string
		v      []float64
		quiero float64
		ok     bool
	}{
		{"tres", []float64{1, 2, 3}, 2, true},
		{"uno", []float64{5}, 5, true},
		{"vacío", nil, 0, false},
	}
	for _, c := range casos {
		t.Run(c.nombre, func(t *testing.T) {
			got, ok := Promedio(c.v)
			if got != c.quiero || ok != c.ok {
				t.Errorf("Promedio(%v) = %v, %v; quiero %v, %v", c.v, got, ok, c.quiero, c.ok)
			}
		})
	}
}
