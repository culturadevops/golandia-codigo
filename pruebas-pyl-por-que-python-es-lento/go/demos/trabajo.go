package main

// trabajo es el mismo que py/trabajo.py: sumar i*i % 7 de desde a hasta-1.
//
//go:noinline
func trabajo(desde, hasta int) int {
	s := 0
	for i := desde; i < hasta; i++ {
		s += i * i % 7
	}
	return s
}
