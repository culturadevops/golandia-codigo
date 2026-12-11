// agente: conecta un modelo LOCAL de Ollama a un servidor MCP con el cliente del SDK oficial.
//
//	agente -modelo qwen2.5:7b -- /archivos-mcp -raiz /datos      (stdio: lanza el servidor como subproceso)
//	agente -http http://srv:8080/mcp "pregunta"                  (HTTP: token en MCP_TOKEN)
//
// El bucle: pide a Ollama una respuesta con la lista de herramientas del servidor; si el modelo pide
// una herramienta, la llama por MCP, le devuelve el resultado y repite. Sin APIs de pago.
package main

import (
	"bytes"
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/exec"
	"strings"
	"time"

	"github.com/modelcontextprotocol/go-sdk/mcp"
)

type mensaje struct {
	Role      string        `json:"role"`
	Content   string        `json:"content"`
	ToolCalls []llamadaTool `json:"tool_calls,omitempty"`
	ToolName  string        `json:"tool_name,omitempty"`
}

type llamadaTool struct {
	Function struct {
		Name      string         `json:"name"`
		Arguments map[string]any `json:"arguments"`
	} `json:"function"`
}

type herramientaOllama struct {
	Type     string `json:"type"`
	Function struct {
		Name        string `json:"name"`
		Description string `json:"description"`
		Parameters  any    `json:"parameters"`
	} `json:"function"`
}

func main() {
	modelo := flag.String("modelo", "qwen2.5:7b", "modelo de Ollama con soporte de herramientas")
	ollama := flag.String("ollama", "http://host.docker.internal:11434", "URL de Ollama")
	urlHTTP := flag.String("http", "", "URL del servidor MCP por HTTP; vacío = stdio con el comando tras --")
	pregunta := flag.String("p", "", "la pregunta")
	vueltas := flag.Int("vueltas", 8, "máximo de idas y vueltas con el modelo")
	flag.Parse()
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Minute)
	defer cancel()

	var tr mcp.Transport
	if *urlHTTP != "" {
		tr = &mcp.StreamableClientTransport{Endpoint: *urlHTTP,
			HTTPClient: &http.Client{Transport: conToken{"Bearer " + os.Getenv("MCP_TOKEN")}}}
	} else {
		args := flag.Args()
		if len(args) == 0 {
			log.Fatal("falta el comando del servidor tras --")
		}
		tr = &mcp.CommandTransport{Command: exec.Command(args[0], args[1:]...)}
	}
	cs, err := mcp.NewClient(&mcp.Implementation{Name: "agente-ollama", Version: "1.0.0"}, nil).Connect(ctx, tr, nil)
	if err != nil {
		log.Fatal(err)
	}
	defer cs.Close()

	// 1. las herramientas del servidor MCP, traducidas al formato de Ollama (el esquema pasa tal cual)
	var tools []herramientaOllama
	for t, err := range cs.Tools(ctx, nil) {
		if err != nil {
			log.Fatal(err)
		}
		var h herramientaOllama
		h.Type = "function"
		h.Function.Name, h.Function.Description, h.Function.Parameters = t.Name, t.Description, t.InputSchema
		tools = append(tools, h)
	}
	fmt.Printf("servidor %s · %d herramientas · modelo %s\n", cs.InitializeResult().ServerInfo.Name, len(tools), *modelo)

	msgs := []mensaje{
		{Role: "system", Content: "Responde en español. Para saber qué hay en los archivos usa las herramientas; no inventes rutas ni datos."},
		{Role: "user", Content: *pregunta},
	}
	for i := 0; i < *vueltas; i++ {
		resp, err := chat(ctx, *ollama, *modelo, msgs, tools)
		if err != nil {
			log.Fatal(err)
		}
		msgs = append(msgs, resp)
		if len(resp.ToolCalls) == 0 {
			fmt.Printf("\nRESPUESTA:\n%s\n", strings.TrimSpace(resp.Content))
			return
		}
		// 2. el modelo pidió herramientas: se ejecutan por MCP y el resultado vuelve al modelo
		for _, tc := range resp.ToolCalls {
			args, _ := json.Marshal(tc.Function.Arguments)
			fmt.Printf("-> %s %s\n", tc.Function.Name, args)
			res, err := cs.CallTool(ctx, &mcp.CallToolParams{Name: tc.Function.Name, Arguments: tc.Function.Arguments})
			var salida string
			switch {
			case err != nil:
				salida = "error: " + err.Error()
			default:
				salida = textoDe(res)
				if res.IsError {
					salida = "error: " + salida
				}
			}
			fmt.Printf("   %s\n", recortar(salida, 110))
			msgs = append(msgs, mensaje{Role: "tool", ToolName: tc.Function.Name, Content: salida})
		}
	}
	fmt.Println("\n(se acabaron las vueltas sin respuesta final)")
}

func chat(ctx context.Context, base, modelo string, msgs []mensaje, tools []herramientaOllama) (mensaje, error) {
	cuerpo, _ := json.Marshal(map[string]any{
		"model": modelo, "messages": msgs, "tools": tools, "stream": false,
		"options": map[string]any{"temperature": 0, "seed": 7},
	})
	req, _ := http.NewRequestWithContext(ctx, http.MethodPost, base+"/api/chat", bytes.NewReader(cuerpo))
	req.Header.Set("Content-Type", "application/json")
	r, err := http.DefaultClient.Do(req)
	if err != nil {
		return mensaje{}, err
	}
	defer r.Body.Close()
	if r.StatusCode != http.StatusOK {
		return mensaje{}, fmt.Errorf("ollama: %s", r.Status)
	}
	var out struct {
		Message mensaje `json:"message"`
	}
	return out.Message, json.NewDecoder(r.Body).Decode(&out)
}

func textoDe(r *mcp.CallToolResult) string {
	var b strings.Builder
	for _, c := range r.Content {
		if t, ok := c.(*mcp.TextContent); ok {
			b.WriteString(t.Text)
		}
	}
	return b.String()
}

func recortar(s string, n int) string {
	s = strings.ReplaceAll(s, "\n", " ")
	if r := []rune(s); len(r) > n {
		return string(r[:n]) + "..."
	}
	return s
}

type conToken struct{ v string }

func (c conToken) RoundTrip(r *http.Request) (*http.Response, error) {
	r = r.Clone(r.Context())
	r.Header.Set("Authorization", c.v)
	return http.DefaultTransport.RoundTrip(r)
}
