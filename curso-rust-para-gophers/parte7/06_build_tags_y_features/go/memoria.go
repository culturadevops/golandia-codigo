//go:build !postgres

package main

func almacen() string { return "en memoria" }
