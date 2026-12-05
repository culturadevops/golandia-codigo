package main

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/redis/go-redis/v9"
)

// Visita es un trabajo de la cola: el JSON que deja la API en corto:visitas.
type Visita struct {
	Codigo string `json:"codigo"`
}

// Procesar decide qué hacer con un trabajo. Es pura: se prueba sin Redis.
func Procesar(trabajo string) (codigo string, err error) {
	var v Visita
	if err := json.Unmarshal([]byte(trabajo), &v); err != nil {
		return "", fmt.Errorf("trabajo ilegible: %w", err)
	}
	if v.Codigo == "" {
		return "", errors.New("trabajo sin código")
	}
	return v.Codigo, nil
}

// Trabajar saca visitas de la cola hasta recibir SIGTERM. La señal se mira ENTRE trabajos, nunca a mitad de
// un BRPOP: si se cortara a mitad, Redis podría haber sacado el trabajo y nadie lo contaría.
func Trabajar() error {
	rdb, err := conectar()
	if err != nil {
		return err
	}
	senal, parar := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer parar()
	ctx := context.Background()
	hechos, fallidos := 0, 0
	fmt.Fprintln(os.Stderr, "worker: esperando trabajos en", claveCola)
	for senal.Err() == nil {
		res, err := rdb.BRPop(ctx, time.Second, claveCola).Result()
		if errors.Is(err, redis.Nil) {
			continue // un segundo sin trabajos: vuelvo a mirar la señal
		}
		if err != nil {
			return fmt.Errorf("redis: %w", err)
		}
		codigo, err := Procesar(res[1])
		if err != nil {
			rdb.LPush(ctx, claveFallidas, res[1]) // a la cola de fallidos, para mirarlo a mano
			fallidos++
			continue
		}
		if err := rdb.HIncrBy(ctx, claveConteo, codigo, 1).Err(); err != nil {
			return fmt.Errorf("redis: %w", err)
		}
		hechos++
	}
	fmt.Fprintf(os.Stderr, "worker: apagando: %d procesados, %d fallidos\n", hechos, fallidos)
	return nil
}
