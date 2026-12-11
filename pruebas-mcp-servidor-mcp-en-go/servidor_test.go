package main

import (
	"context"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"strings"
	"testing"

	"github.com/modelcontextprotocol/go-sdk/mcp"
)

const tokenPrueba = "token-de-prueba-de-32-caracteres!!"

// carpeta de prueba: raiz/notas/a.md, raiz/docs/api.md, y fuera/secreto.txt al lado (fuera de la raíz).
func preparar(t *testing.T) (raiz string) {
	t.Helper()
	base := t.TempDir()
	raiz = filepath.Join(base, "raiz")
	escribir(t, filepath.Join(raiz, "notas", "a.md"), "# Despliegue\nEl puerto es 8080.\n")
	escribir(t, filepath.Join(raiz, "docs", "api.md"), "GET /salud responde ok\n")
	escribir(t, filepath.Join(base, "fuera", "secreto.txt"), "clave=1234\n")
	// un enlace simbólico DENTRO de la raíz que apunta FUERA: la trampa clásica
	if err := os.Symlink(filepath.Join(base, "fuera"), filepath.Join(raiz, "atajo")); err != nil {
		t.Fatal(err)
	}
	return raiz
}

func escribir(t *testing.T, p, s string) {
	t.Helper()
	if err := os.MkdirAll(filepath.Dir(p), 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(p, []byte(s), 0o644); err != nil {
		t.Fatal(err)
	}
}

// conectar: servidor y cliente del SDK unidos en memoria, sin procesos ni red.
func conectar(t *testing.T, raiz string) *mcp.ClientSession {
	t.Helper()
	root, err := os.OpenRoot(raiz)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { root.Close() })
	ctx := context.Background()
	ts, tc := mcp.NewInMemoryTransports()
	if _, err := NuevoServidor(root, false).Connect(ctx, ts, nil); err != nil {
		t.Fatal(err)
	}
	cs, err := mcp.NewClient(&mcp.Implementation{Name: "test", Version: "1"}, nil).Connect(ctx, tc, nil)
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { cs.Close() })
	return cs
}

func llamar(t *testing.T, cs *mcp.ClientSession, nombre string, args map[string]any) (*mcp.CallToolResult, error) {
	t.Helper()
	return cs.CallTool(context.Background(), &mcp.CallToolParams{Name: nombre, Arguments: args})
}

func texto(r *mcp.CallToolResult) string {
	var b strings.Builder
	for _, c := range r.Content {
		if tc, ok := c.(*mcp.TextContent); ok {
			b.WriteString(tc.Text)
		}
	}
	return b.String()
}

func TestHerramientas(t *testing.T) {
	cs := conectar(t, preparar(t))
	var nombres []string
	for tool, err := range cs.Tools(context.Background(), nil) {
		if err != nil {
			t.Fatal(err)
		}
		nombres = append(nombres, tool.Name)
	}
	if got := strings.Join(nombres, ","); got != "buscar_texto,crear_nota,leer_archivo,listar_archivos" {
		t.Fatalf("herramientas = %s", got)
	}
}

func TestLeerArchivo(t *testing.T) {
	cs := conectar(t, preparar(t))
	r, err := llamar(t, cs, "leer_archivo", map[string]any{"ruta": "notas/a.md"})
	if err != nil || r.IsError {
		t.Fatalf("err=%v resultado=%s", err, texto(r))
	}
	if !strings.Contains(texto(r), "8080") {
		t.Fatalf("no trae el contenido: %s", texto(r))
	}
}

func TestNoSaleDeLaRaiz(t *testing.T) {
	cs := conectar(t, preparar(t))
	for _, ruta := range []string{"../fuera/secreto.txt", "/etc/passwd", "atajo/secreto.txt"} {
		r, err := llamar(t, cs, "leer_archivo", map[string]any{"ruta": ruta})
		if err != nil {
			t.Fatalf("%s: error de protocolo %v; se esperaba un error de herramienta", ruta, err)
		}
		if !r.IsError || strings.Contains(texto(r), "clave=1234") {
			t.Fatalf("%s: se leyó algo de fuera: %s", ruta, texto(r))
		}
		t.Logf("%-22s -> %s", ruta, texto(r))
	}
}

func TestEsquemaRechaza(t *testing.T) {
	cs := conectar(t, preparar(t))
	casos := []struct {
		herramienta string
		args        map[string]any
	}{
		{"leer_archivo", map[string]any{"ruta": "notas/a.md", "max_bytes": 999999}},
		{"leer_archivo", map[string]any{}},
		{"buscar_texto", map[string]any{"texto": "a"}},
		{"crear_nota", map[string]any{"nombre": "../../pwn", "contenido": "x"}},
	}
	for _, c := range casos {
		r, err := llamar(t, cs, c.herramienta, c.args)
		if err == nil && !r.IsError {
			t.Fatalf("%s %v: debía fallar", c.herramienta, c.args)
		}
		msg := ""
		if err != nil {
			msg = "protocolo: " + err.Error()
		} else {
			msg = "herramienta: " + texto(r)
		}
		t.Logf("%s %v -> %s", c.herramienta, c.args, msg)
	}
}

func TestHerramientaInexistente(t *testing.T) {
	cs := conectar(t, preparar(t))
	_, err := llamar(t, cs, "borrar_todo", map[string]any{})
	if err == nil {
		t.Fatal("una herramienta que no existe debía ser un error de protocolo")
	}
	t.Logf("borrar_todo -> protocolo: %v", err)
}

func TestCrearNotaNoSobrescribe(t *testing.T) {
	cs := conectar(t, preparar(t))
	args := map[string]any{"nombre": "nueva", "contenido": "hola"}
	if r, err := llamar(t, cs, "crear_nota", args); err != nil || r.IsError {
		t.Fatalf("primera vez: %v %s", err, texto(r))
	}
	r, err := llamar(t, cs, "crear_nota", args)
	if err != nil || !r.IsError {
		t.Fatalf("la segunda vez debía ser un error de herramienta: %v", err)
	}
	t.Logf("segunda vez -> %s", texto(r))
}

func TestRecursos(t *testing.T) {
	cs := conectar(t, preparar(t))
	ctx := context.Background()
	r, err := cs.ReadResource(ctx, &mcp.ReadResourceParams{URI: "archivos://docs/api.md"})
	if err != nil || !strings.Contains(r.Contents[0].Text, "/salud") {
		t.Fatalf("leer recurso: %v", err)
	}
	if _, err := cs.ReadResource(ctx, &mcp.ReadResourceParams{URI: "archivos://no/existe.md"}); err == nil {
		t.Fatal("un recurso que no existe debía dar error")
	} else {
		t.Logf("archivos://no/existe.md -> %v", err)
	}
	idx, err := cs.ReadResource(ctx, &mcp.ReadResourceParams{URI: "indice://archivos"})
	if err != nil || !strings.Contains(idx.Contents[0].Text, "notas/a.md") {
		t.Fatalf("índice: %v", err)
	}
}

func TestPrompts(t *testing.T) {
	cs := conectar(t, preparar(t))
	r, err := cs.GetPrompt(context.Background(), &mcp.GetPromptParams{Name: "revisar_nota", Arguments: map[string]string{"ruta": "notas/a.md"}})
	if err != nil {
		t.Fatal(err)
	}
	if _, ok := r.Messages[0].Content.(*mcp.EmbeddedResource); !ok || len(r.Messages) != 2 {
		t.Fatalf("se esperaba el archivo incrustado y una instrucción")
	}
}

func TestHTTPPideToken(t *testing.T) {
	root, err := os.OpenRoot(preparar(t))
	if err != nil {
		t.Fatal(err)
	}
	defer root.Close()
	hs := httptest.NewServer(Manejador(NuevoServidor(root, true), tokenPrueba))
	defer hs.Close()

	// sin token: 401
	resp, err := http.Post(hs.URL+"/mcp", "application/json", strings.NewReader(`{"jsonrpc":"2.0","id":1,"method":"tools/list"}`))
	if err != nil {
		t.Fatal(err)
	}
	resp.Body.Close()
	if resp.StatusCode != http.StatusUnauthorized {
		t.Fatalf("sin token: %d", resp.StatusCode)
	}
	t.Logf("sin token -> %s", resp.Status)

	// con token: el cliente del SDK conecta y ve 3 herramientas (solo lectura)
	tr := &mcp.StreamableClientTransport{Endpoint: hs.URL + "/mcp",
		HTTPClient: &http.Client{Transport: conCabecera{"Bearer " + tokenPrueba}}}
	cs, err := mcp.NewClient(&mcp.Implementation{Name: "test", Version: "1"}, nil).Connect(context.Background(), tr, nil)
	if err != nil {
		t.Fatal(err)
	}
	defer cs.Close()
	n := 0
	for _, err := range cs.Tools(context.Background(), nil) {
		if err != nil {
			t.Fatal(err)
		}
		n++
	}
	if n != 3 {
		t.Fatalf("con -solo-lectura debían ser 3 herramientas, hay %d", n)
	}
	t.Logf("con token -> %d herramientas, versión %s", n, cs.InitializeResult().ProtocolVersion)
}

type conCabecera struct{ v string }

func (c conCabecera) RoundTrip(r *http.Request) (*http.Response, error) {
	r = r.Clone(r.Context())
	r.Header.Set("Authorization", c.v)
	return http.DefaultTransport.RoundTrip(r)
}

func TestBuscarPorPalabras(t *testing.T) {
	cs := conectar(t, preparar(t))
	// las palabras no van seguidas en el archivo («El puerto es 8080»)
	r, err := llamar(t, cs, "buscar_texto", map[string]any{"texto": "8080 puerto"})
	if err != nil || r.IsError || !strings.Contains(texto(r), `"total":1`) {
		t.Fatalf("err=%v resultado=%s", err, texto(r))
	}
}

func TestErrorConPista(t *testing.T) {
	cs := conectar(t, preparar(t))
	r, err := llamar(t, cs, "listar_archivos", map[string]any{"carpeta": "incidentes"})
	if err != nil || !r.IsError || !strings.Contains(texto(r), "notas/") {
		t.Fatalf("err=%v resultado=%s", err, texto(r))
	}
	t.Logf("incidentes -> %s", texto(r))
}
