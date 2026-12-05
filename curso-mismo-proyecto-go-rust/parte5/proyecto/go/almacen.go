package main

import (
	"bytes"
	"encoding/json"
	"errors"
	"io/fs"
	"os"
	"slices"
	"strings"
)

type Enlace struct {
	Codigo string `json:"codigo"`
	URL    string `json:"url"`
}

// Cargar lee el archivo de enlaces. Si no existe, es una lista vacía.
func Cargar(ruta string) ([]Enlace, error) {
	datos, err := os.ReadFile(ruta)
	if errors.Is(err, fs.ErrNotExist) {
		return nil, nil
	}
	if err != nil {
		return nil, err
	}
	var enlaces []Enlace
	return enlaces, json.Unmarshal(datos, &enlaces)
}

// Guardar escribe los enlaces ordenados por código, con sangría de dos espacios y sin escapar & < >.
func Guardar(ruta string, enlaces []Enlace) error {
	slices.SortFunc(enlaces, func(a, b Enlace) int { return strings.Compare(a.Codigo, b.Codigo) })
	if enlaces == nil {
		enlaces = []Enlace{}
	}
	var buf bytes.Buffer
	enc := json.NewEncoder(&buf)
	enc.SetEscapeHTML(false)
	enc.SetIndent("", "  ")
	if err := enc.Encode(enlaces); err != nil {
		return err
	}
	return os.WriteFile(ruta, buf.Bytes(), 0o644)
}
