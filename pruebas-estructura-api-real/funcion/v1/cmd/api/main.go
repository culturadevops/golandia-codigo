package main

import (
	"context"
	"fmt"
	"io"
	"net"
	"net/http"
	"os"
	"os/signal"

	"tienda/internal/clientes"
	"tienda/internal/pedidos"
)

func main() {
	ctx, parar := signal.NotifyContext(context.Background(), os.Interrupt)
	defer parar()
	if err := run(ctx, os.Getenv, os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

// run arma la aplicación y la sirve hasta que ctx se cancela. Es lo que prueban los tests.
func run(ctx context.Context, getenv func(string) string, salida io.Writer) error {
	dir := getenv("DIRECCION")
	if dir == "" {
		dir = "127.0.0.1:8080"
	}
	registro := clientes.NuevoRegistro()
	libro := pedidos.NuevoLibro(registro)

	mux := http.NewServeMux()
	registro.Rutas(mux)
	libro.Rutas(mux)

	ln, err := net.Listen("tcp", dir)
	if err != nil {
		return fmt.Errorf("escuchar en %s: %w", dir, err)
	}
	fmt.Fprintln(salida, "escuchando en", ln.Addr())
	srv := &http.Server{Handler: mux}
	go func() { <-ctx.Done(); srv.Close() }()
	if err := srv.Serve(ln); err != http.ErrServerClosed {
		return err
	}
	return nil
}
