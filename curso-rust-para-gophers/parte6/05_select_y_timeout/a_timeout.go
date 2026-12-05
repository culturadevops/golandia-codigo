package main

import (
	"context"
	"fmt"
	"time"
)

func consulta(ctx context.Context, dura time.Duration) (string, error) {
	select {
	case <-time.After(dura):
		return "respuesta", nil
	case <-ctx.Done(): // alguien canceló, o se acabó el tiempo
		return "", ctx.Err()
	}
}

func main() {
	for _, dura := range []time.Duration{200 * time.Millisecond, 2 * time.Second} {
		ctx, cancel := context.WithTimeout(context.Background(), 500*time.Millisecond)
		inicio := time.Now()
		r, err := consulta(ctx, dura)
		cancel()
		fmt.Printf("consulta de %v: %q, error %v (%v)\n", dura, r, err, time.Since(inicio).Round(100*time.Millisecond))
	}
}
