package main

import (
	"errors"
	"testing"
)

func TestCodigo(t *testing.T) {
	c := Codigo("https://go.dev")
	if len(c) != 7 || c != Codigo("https://go.dev") || c == Codigo("https://go.dev/") {
		t.Fatalf("Codigo = %q", c)
	}
}

func TestValidar(t *testing.T) {
	casos := []struct {
		url  string
		peor error
	}{
		{"https://go.dev", nil},
		{"ftp://go.dev", ErrEsquema},
		{"https://", ErrSinHost},
	}
	for _, c := range casos {
		if err := Validar(c.url); !errors.Is(err, c.peor) {
			t.Errorf("Validar(%q) = %v; quiero %v", c.url, err, c.peor)
		}
	}
}
