package main

import (
	"errors"
	"fmt"
	"hash/fnv"
	"net/url"
)

const alfabeto = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"

// Codigo da 7 caracteres en base 62 a partir del hash FNV-1a de 64 bits de la URL.
// El mismo algoritmo en Go y en Rust: la misma URL da el mismo código en los dos.
func Codigo(u string) string {
	h := fnv.New64a()
	h.Write([]byte(u))
	n := h.Sum64()
	b := make([]byte, 7)
	for i := range b {
		b[i] = alfabeto[n%62]
		n /= 62
	}
	return string(b)
}

var (
	ErrEsquema = errors.New("la URL tiene que empezar por http:// o https://")
	ErrSinHost = errors.New("la URL no tiene servidor")
)

// Validar acepta solo URLs http o https con servidor.
func Validar(s string) error {
	u, err := url.Parse(s)
	if err != nil {
		return fmt.Errorf("URL inválida: %w", err)
	}
	if u.Scheme != "http" && u.Scheme != "https" {
		return ErrEsquema
	}
	if u.Host == "" {
		return ErrSinHost
	}
	return nil
}
