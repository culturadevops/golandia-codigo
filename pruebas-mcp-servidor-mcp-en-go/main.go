package main

import (
	"context"
	"crypto/subtle"
	"errors"
	"flag"
	"log"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/modelcontextprotocol/go-sdk/auth"
	"github.com/modelcontextprotocol/go-sdk/mcp"
)

func main() {
	raiz := flag.String("raiz", ".", "la ÚNICA carpeta a la que el servidor puede acceder")
	dir := flag.String("http", "", "escuchar por HTTP en esta dirección (p. ej. :8080); vacío = stdio")
	soloLectura := flag.Bool("solo-lectura", false, "no registrar crear_nota")
	v1 := flag.Bool("v1", false, "la primera versión: búsqueda literal y errores secos (para comparar)")
	flag.Parse()

	// En stdio, stdout es el canal del protocolo: los logs van SIEMPRE a stderr.
	log.SetOutput(os.Stderr)

	root, err := os.OpenRoot(*raiz)
	if err != nil {
		log.Fatalf("no puedo abrir la raíz: %v", err)
	}
	defer root.Close()
	srv := nuevoServidor(root, *soloLectura, *v1)

	ctx, parar := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer parar()

	if *dir == "" {
		if err := srv.Run(ctx, &mcp.StdioTransport{}); err != nil {
			log.Fatal(err)
		}
		return
	}

	token := os.Getenv("MCP_TOKEN")
	if len(token) < 32 {
		log.Fatal("por HTTP hace falta MCP_TOKEN (32 caracteres o más)")
	}
	hs := &http.Server{Addr: *dir, Handler: Manejador(srv, token), ReadHeaderTimeout: 5 * time.Second}
	go func() {
		<-ctx.Done()
		apagar, cancelar := context.WithTimeout(context.Background(), 5*time.Second)
		defer cancelar()
		hs.Shutdown(apagar)
	}()
	log.Printf("archivos-mcp escuchando en %s/mcp (raíz %s)", *dir, *raiz)
	if err := hs.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
		log.Fatal(err)
	}
}

// Manejador: /mcp con streamable HTTP detrás de un token Bearer, y /salud sin token.
func Manejador(srv *mcp.Server, token string) http.Handler {
	mcpH := mcp.NewStreamableHTTPHandler(func(*http.Request) *mcp.Server { return srv },
		&mcp.StreamableHTTPOptions{Stateless: true}) // la versión 2026-07-28 de la especificación lo exige

	verificar := func(ctx context.Context, t string, r *http.Request) (*auth.TokenInfo, error) {
		if subtle.ConstantTimeCompare([]byte(t), []byte(token)) != 1 {
			return nil, auth.ErrInvalidToken
		}
		return &auth.TokenInfo{UserID: "local"}, nil
	}
	conToken := auth.RequireBearerToken(verificar, &auth.RequireBearerTokenOptions{AllowMissingExpiration: true})

	mux := http.NewServeMux()
	mux.Handle("/mcp", conToken(mcpH))
	mux.HandleFunc("GET /salud", func(w http.ResponseWriter, r *http.Request) { w.Write([]byte("ok\n")) })
	return mux
}
