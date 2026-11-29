package pedidos

import "testing"

type clientesFalsos map[int]bool

func (c clientesFalsos) Existe(id int) bool { return c[id] }

func TestPedidoDeClienteQueNoExiste(t *testing.T) {
	l := NuevoLibro(clientesFalsos{})
	if _, err := l.crear(99, 100); err != ErrClienteNoExiste {
		t.Fatalf("err = %v", err)
	}
}
