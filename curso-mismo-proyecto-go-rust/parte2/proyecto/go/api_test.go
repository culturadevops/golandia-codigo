package main

import (
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

// httptest: la API se prueba sin abrir un puerto.
func TestCrearYRedirigir(t *testing.T) {
	s := &Servidor{enlaces: map[string]string{}}
	h := s.Rutas()

	w := httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest("POST", "/enlaces", strings.NewReader(`{"url":"https://go.dev"}`)))
	if w.Code != http.StatusCreated || w.Body.String() != "{\"codigo\":\"ZRA12Rz\",\"url\":\"https://go.dev\"}\n" {
		t.Fatalf("crear: %d %q", w.Code, w.Body.String())
	}

	w = httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest("GET", "/ZRA12Rz", nil))
	if w.Code != http.StatusFound || w.Header().Get("Location") != "https://go.dev" {
		t.Fatalf("redirigir: %d %q", w.Code, w.Header().Get("Location"))
	}

	w = httptest.NewRecorder()
	h.ServeHTTP(w, httptest.NewRequest("POST", "/enlaces", strings.NewReader(`{"url":`)))
	if w.Code != http.StatusBadRequest {
		t.Fatalf("JSON roto: %d", w.Code)
	}
}
