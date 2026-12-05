package main

import "testing"

func TestProcesar(t *testing.T) {
	casos := []struct {
		trabajo, codigo string
		falla           bool
	}{
		{`{"codigo":"ZRA12Rz"}`, "ZRA12Rz", false},
		{`{"codigo":""}`, "", true},
		{`no es json`, "", true},
	}
	for _, c := range casos {
		codigo, err := Procesar(c.trabajo)
		if codigo != c.codigo || (err != nil) != c.falla {
			t.Errorf("Procesar(%q) = %q, %v", c.trabajo, codigo, err)
		}
	}
}
