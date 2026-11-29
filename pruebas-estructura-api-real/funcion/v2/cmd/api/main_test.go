package main

import (
	"bytes"
	"context"
	"io"
	"net/http"
	"strings"
	"testing"
	"time"
)

func TestRunDePuntaAPunta(t *testing.T) {
	ctx, cancelar := context.WithCancel(context.Background())
	defer cancelar()
	env := map[string]string{"DIRECCION": "127.0.0.1:18080"}
	var salida bytes.Buffer
	go run(ctx, func(k string) string { return env[k] }, &salida)
	time.Sleep(200 * time.Millisecond)

	post := func(ruta, cuerpo string) string {
		r, err := http.Post("http://127.0.0.1:18080"+ruta, "application/json", strings.NewReader(cuerpo))
		if err != nil {
			t.Fatal(err)
		}
		defer r.Body.Close()
		b, _ := io.ReadAll(r.Body)
		return strings.TrimSpace(string(b))
	}
	if got := post("/clientes", `{"nombre":"Ana"}`); got != `{"id":1,"nombre":"Ana"}` {
		t.Fatalf("cliente = %s", got)
	}
	if got := post("/pedidos", `{"cliente_id":1,"total":1000}`); !strings.HasPrefix(got, `{"id":1,"cliente_id":1,"total":1000`) {
		t.Fatalf("pedido = %s", got)
	}
	if got := post("/pedidos", `{"cliente_id":7,"total":1000}`); got != "el cliente no existe" {
		t.Fatalf("pedido de cliente inexistente = %s", got)
	}
}
