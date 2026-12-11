// Package main: un servidor MCP de archivos, confinado a UNA carpeta.
//
// Herramientas (tools) con esquema tipado, recursos (resources), plantillas (prompts) y errores
// bien devueltos, con el SDK oficial github.com/modelcontextprotocol/go-sdk.
package main

import (
	"bufio"
	"context"
	"errors"
	"fmt"
	"io"
	"io/fs"
	"net/url"
	"os"
	"path"
	"path/filepath"
	"strings"
	"unicode/utf8"

	"github.com/google/jsonschema-go/jsonschema"
	"github.com/modelcontextprotocol/go-sdk/mcp"
)

const (
	maxLecturaPorDefecto = 8 * 1024
	maxLectura           = 64 * 1024
	maxCoincidencias     = 50
	maxArchivoBuscar     = 1 << 20
)

// ---------- entradas y salidas tipadas: de aquí sale el esquema JSON ----------

type ListarIn struct {
	Carpeta string `json:"carpeta,omitempty" jsonschema:"carpeta relativa a la raíz; vacío es la raíz"`
}

type Entrada struct {
	Nombre string `json:"nombre"`
	Tipo   string `json:"tipo" jsonschema:"archivo o carpeta"`
	Bytes  int64  `json:"bytes"`
}

type ListarOut struct {
	Carpeta  string    `json:"carpeta"`
	Entradas []Entrada `json:"entradas"`
}

type LeerIn struct {
	Ruta     string `json:"ruta" jsonschema:"ruta relativa a la raíz, por ejemplo notas/despliegue.md"`
	MaxBytes int    `json:"max_bytes,omitempty" jsonschema:"cuántos bytes leer como máximo"`
}

type LeerOut struct {
	Ruta      string `json:"ruta"`
	Bytes     int    `json:"bytes"`
	Truncado  bool   `json:"truncado"`
	Contenido string `json:"contenido"`
}

type BuscarIn struct {
	Texto     string `json:"texto" jsonschema:"palabras a buscar, separadas por espacios"`
	Extension string `json:"extension,omitempty" jsonschema:"solo archivos con esta extensión, por ejemplo .md"`
}

type Coincidencia struct {
	Ruta  string `json:"ruta"`
	Linea int    `json:"linea"`
	Texto string `json:"texto"`
}

type BuscarOut struct {
	Total         int            `json:"total"`
	Coincidencias []Coincidencia `json:"coincidencias"`
}

type NotaIn struct {
	Nombre    string `json:"nombre" jsonschema:"nombre del archivo sin extensión: minúsculas, números y guiones"`
	Contenido string `json:"contenido" jsonschema:"texto en Markdown"`
}

type NotaOut struct {
	Ruta  string `json:"ruta"`
	Bytes int    `json:"bytes"`
}

// ---------- el servidor ----------

// NuevoServidor monta el servidor sobre una raíz ya abierta con os.OpenRoot:
// toda lectura y escritura pasa por ella, así que nada puede salir de la carpeta.
func NuevoServidor(raiz *os.Root, soloLectura bool) *mcp.Server {
	return nuevoServidor(raiz, soloLectura, false)
}

// v1=true reproduce la PRIMERA versión: buscar_texto con el texto entero tal cual, y errores secos
// («no such file or directory»). Con ella el modelo buscaba, no encontraba y se rendía. Ver SALIDA.md.
func nuevoServidor(raiz *os.Root, soloLectura, v1 bool) *mcp.Server {
	s := mcp.NewServer(&mcp.Implementation{Name: "archivos-mcp", Version: "1.0.0"}, &mcp.ServerOptions{
		Instructions: "Archivos de UNA carpeta. Usa listar_archivos o buscar_texto antes de leer_archivo. " +
			"Las rutas son relativas a la raíz.",
	})
	a := &archivos{raiz: raiz, v1: v1}
	descBuscar := "Busca líneas que contengan TODAS las palabras del texto, en cualquier orden y sin distinguir " +
		"mayúsculas. Devuelve ruta, número de línea y la línea (máximo 50)."
	if v1 {
		descBuscar = "Busca un texto en todos los archivos y devuelve ruta, línea y la línea entera (máximo 50)."
	}

	mcp.AddTool(s, &mcp.Tool{
		Name:        "listar_archivos",
		Description: "Lista los archivos y carpetas de una carpeta (relativa a la raíz).",
		Annotations: &mcp.ToolAnnotations{ReadOnlyHint: true},
	}, a.listar)

	mcp.AddTool(s, &mcp.Tool{
		Name:        "leer_archivo",
		Description: "Lee un archivo de texto. Devuelve como mucho max_bytes (8 KiB por defecto, 64 KiB como máximo).",
		InputSchema: esquemaLeer(),
		Annotations: &mcp.ToolAnnotations{ReadOnlyHint: true},
	}, a.leer)

	mcp.AddTool(s, &mcp.Tool{
		Name:        "buscar_texto",
		Description: descBuscar,
		InputSchema: esquemaBuscar(),
		Annotations: &mcp.ToolAnnotations{ReadOnlyHint: true},
	}, a.buscar)

	if !soloLectura {
		mcp.AddTool(s, &mcp.Tool{
			Name:        "crear_nota",
			Description: "Crea notas/<nombre>.md. Nunca sobrescribe: si ya existe, falla.",
			InputSchema: esquemaNota(),
			Annotations: &mcp.ToolAnnotations{DestructiveHint: jsonschema.Ptr(false)},
		}, a.crearNota)
	}

	s.AddResource(&mcp.Resource{
		URI:         "indice://archivos",
		Name:        "indice",
		Description: "Todos los archivos de la carpeta, uno por línea, con su tamaño.",
		MIMEType:    "text/plain",
	}, a.indice)

	s.AddResourceTemplate(&mcp.ResourceTemplate{
		URITemplate: "archivos://{+ruta}",
		Name:        "archivo",
		Description: "El contenido de un archivo de la carpeta.",
		MIMEType:    "text/plain",
	}, a.recurso)

	s.AddPrompt(&mcp.Prompt{
		Name:        "resumir_carpeta",
		Description: "Pide al modelo un resumen de una carpeta usando las herramientas.",
		Arguments:   []*mcp.PromptArgument{{Name: "carpeta", Description: "carpeta relativa a la raíz", Required: true}},
	}, a.promptResumir)

	s.AddPrompt(&mcp.Prompt{
		Name:        "revisar_nota",
		Description: "Mete el archivo en el mensaje y pide una revisión.",
		Arguments:   []*mcp.PromptArgument{{Name: "ruta", Description: "ruta del archivo", Required: true}},
	}, a.promptRevisar)

	return s
}

// ---------- esquemas: inferidos del struct y luego ajustados ----------

func esquemaLeer() *jsonschema.Schema {
	e, err := jsonschema.For[LeerIn](nil)
	if err != nil {
		panic(err)
	}
	e.Properties["ruta"].MinLength = jsonschema.Ptr(1)
	e.Properties["max_bytes"].Minimum = jsonschema.Ptr(1.0)
	e.Properties["max_bytes"].Maximum = jsonschema.Ptr(float64(maxLectura))
	return e
}

func esquemaBuscar() *jsonschema.Schema {
	e, err := jsonschema.For[BuscarIn](nil)
	if err != nil {
		panic(err)
	}
	e.Properties["texto"].MinLength = jsonschema.Ptr(2)
	e.Properties["texto"].MaxLength = jsonschema.Ptr(200)
	e.Properties["extension"].Pattern = `^\.[a-z0-9]{1,8}$`
	return e
}

func esquemaNota() *jsonschema.Schema {
	e, err := jsonschema.For[NotaIn](nil)
	if err != nil {
		panic(err)
	}
	e.Properties["nombre"].Pattern = `^[a-z0-9-]{1,40}$`
	e.Properties["contenido"].MaxLength = jsonschema.Ptr(10000)
	return e
}

// ---------- validación de rutas: primera línea; os.Root es la segunda ----------

func rutaLocal(r string) (string, error) {
	if r == "" || r == "." {
		return ".", nil
	}
	if !filepath.IsLocal(r) {
		return "", fmt.Errorf("ruta no permitida %q: tiene que ser relativa y quedarse dentro de la carpeta", r)
	}
	return filepath.ToSlash(filepath.Clean(r)), nil
}

type archivos struct {
	raiz *os.Root
	v1   bool
}

func (a *archivos) listar(ctx context.Context, req *mcp.CallToolRequest, in ListarIn) (*mcp.CallToolResult, ListarOut, error) {
	dir, err := rutaLocal(in.Carpeta)
	if err != nil {
		return nil, ListarOut{}, err
	}
	f, err := a.raiz.Open(dir)
	if err != nil {
		return nil, ListarOut{}, a.pista(dir, err)
	}
	defer f.Close()
	ents, err := f.ReadDir(-1)
	if err != nil {
		return nil, ListarOut{}, err
	}
	out := ListarOut{Carpeta: dir, Entradas: []Entrada{}}
	for _, e := range ents {
		en := Entrada{Nombre: e.Name(), Tipo: "archivo"}
		if e.IsDir() {
			en.Tipo = "carpeta"
		} else if info, err := e.Info(); err == nil {
			en.Bytes = info.Size()
		}
		out.Entradas = append(out.Entradas, en)
	}
	return nil, out, nil
}

func (a *archivos) leer(ctx context.Context, req *mcp.CallToolRequest, in LeerIn) (*mcp.CallToolResult, LeerOut, error) {
	r, err := rutaLocal(in.Ruta)
	if err != nil {
		return nil, LeerOut{}, err
	}
	limite := in.MaxBytes
	if limite == 0 {
		limite = maxLecturaPorDefecto
	}
	datos, trunc, err := a.leerHasta(r, limite)
	if err != nil {
		return nil, LeerOut{}, a.pista(r, err)
	}
	return nil, LeerOut{Ruta: r, Bytes: len(datos), Truncado: trunc, Contenido: string(datos)}, nil
}

// pista convierte «no existe» en un error que le dice al modelo qué SÍ hay y qué hacer:
// el modelo lee el texto del error y decide el siguiente paso con él.
func (a *archivos) pista(r string, err error) error {
	if a.v1 || !errors.Is(err, fs.ErrNotExist) {
		return err
	}
	var hay []string
	if ents, e := fs.ReadDir(a.raiz.FS(), "."); e == nil {
		for _, en := range ents {
			nombre := en.Name()
			if en.IsDir() {
				nombre += "/"
			}
			hay = append(hay, nombre)
		}
	}
	return fmt.Errorf("%s no existe. En la raíz hay: %s. Prueba buscar_texto con una o dos palabras, "+
		"o listar_archivos de una de esas carpetas", r, strings.Join(hay, ", "))
}

func (a *archivos) leerHasta(r string, limite int) ([]byte, bool, error) {
	f, err := a.raiz.Open(r)
	if err != nil {
		return nil, false, err
	}
	defer f.Close()
	info, err := f.Stat()
	if err != nil {
		return nil, false, err
	}
	if info.IsDir() {
		return nil, false, fmt.Errorf("%s es una carpeta: usa listar_archivos", r)
	}
	datos, err := io.ReadAll(io.LimitReader(f, int64(limite)+1))
	if err != nil {
		return nil, false, err
	}
	trunc := len(datos) > limite
	if trunc {
		datos = datos[:limite]
		for len(datos) > 0 && !utf8.Valid(datos) { // no cortar una letra por la mitad
			datos = datos[:len(datos)-1]
		}
	}
	if !utf8.Valid(datos) {
		return nil, false, fmt.Errorf("%s no es texto UTF-8", r)
	}
	return datos, trunc, nil
}

func (a *archivos) buscar(ctx context.Context, req *mcp.CallToolRequest, in BuscarIn) (*mcp.CallToolResult, BuscarOut, error) {
	palabras := strings.Fields(strings.ToLower(in.Texto))
	if a.v1 {
		palabras = []string{strings.ToLower(in.Texto)}
	}
	out := BuscarOut{Coincidencias: []Coincidencia{}}
	err := fs.WalkDir(a.raiz.FS(), ".", func(p string, d fs.DirEntry, err error) error {
		if err != nil {
			return nil // una carpeta ilegible no tumba la búsqueda
		}
		if ctx.Err() != nil {
			return ctx.Err()
		}
		if d.IsDir() || (in.Extension != "" && path.Ext(p) != in.Extension) {
			return nil
		}
		if info, err := d.Info(); err != nil || info.Size() > maxArchivoBuscar {
			return nil
		}
		f, err := a.raiz.Open(p)
		if err != nil {
			return nil
		}
		defer f.Close()
		sc := bufio.NewScanner(f)
		for n := 1; sc.Scan(); n++ {
			if contieneTodas(strings.ToLower(sc.Text()), palabras) {
				out.Total++
				if len(out.Coincidencias) < maxCoincidencias {
					out.Coincidencias = append(out.Coincidencias, Coincidencia{Ruta: p, Linea: n, Texto: strings.TrimSpace(sc.Text())})
				}
			}
		}
		return nil
	})
	if err != nil {
		return nil, BuscarOut{}, err
	}
	return nil, out, nil
}

func contieneTodas(linea string, palabras []string) bool {
	for _, p := range palabras {
		if !strings.Contains(linea, p) {
			return false
		}
	}
	return len(palabras) > 0
}

func (a *archivos) crearNota(ctx context.Context, req *mcp.CallToolRequest, in NotaIn) (*mcp.CallToolResult, NotaOut, error) {
	if err := a.raiz.Mkdir("notas", 0o755); err != nil && !errors.Is(err, fs.ErrExist) {
		return nil, NotaOut{}, err
	}
	r := "notas/" + in.Nombre + ".md"
	f, err := a.raiz.OpenFile(r, os.O_WRONLY|os.O_CREATE|os.O_EXCL, 0o644)
	if errors.Is(err, fs.ErrExist) {
		return nil, NotaOut{}, fmt.Errorf("%s ya existe y no se sobrescribe: elige otro nombre", r)
	}
	if err != nil {
		return nil, NotaOut{}, err
	}
	n, err := f.WriteString(in.Contenido)
	if cerr := f.Close(); err == nil {
		err = cerr
	}
	if err != nil {
		return nil, NotaOut{}, err
	}
	return nil, NotaOut{Ruta: r, Bytes: n}, nil
}

// ---------- recursos ----------

func (a *archivos) indice(ctx context.Context, req *mcp.ReadResourceRequest) (*mcp.ReadResourceResult, error) {
	var b strings.Builder
	err := fs.WalkDir(a.raiz.FS(), ".", func(p string, d fs.DirEntry, err error) error {
		if err != nil || d.IsDir() {
			return nil
		}
		if info, err := d.Info(); err == nil {
			fmt.Fprintf(&b, "%s\t%d\n", p, info.Size())
		}
		return nil
	})
	if err != nil {
		return nil, err
	}
	return &mcp.ReadResourceResult{Contents: []*mcp.ResourceContents{
		{URI: req.Params.URI, MIMEType: "text/plain", Text: b.String()},
	}}, nil
}

func (a *archivos) recurso(ctx context.Context, req *mcp.ReadResourceRequest) (*mcp.ReadResourceResult, error) {
	uri := req.Params.URI
	crudo := strings.TrimPrefix(uri, "archivos://")
	r, err := url.PathUnescape(crudo)
	if err != nil {
		return nil, mcp.ResourceNotFoundError(uri)
	}
	if r, err = rutaLocal(r); err != nil {
		return nil, mcp.ResourceNotFoundError(uri)
	}
	datos, _, err := a.leerHasta(r, maxLectura)
	if errors.Is(err, fs.ErrNotExist) {
		return nil, mcp.ResourceNotFoundError(uri)
	}
	if err != nil {
		return nil, err
	}
	return &mcp.ReadResourceResult{Contents: []*mcp.ResourceContents{
		{URI: uri, MIMEType: "text/plain", Text: string(datos)},
	}}, nil
}

// ---------- prompts ----------

func (a *archivos) promptResumir(ctx context.Context, req *mcp.GetPromptRequest) (*mcp.GetPromptResult, error) {
	c := req.Params.Arguments["carpeta"]
	return &mcp.GetPromptResult{
		Description: "Resumen de " + c,
		Messages: []*mcp.PromptMessage{{Role: "user", Content: &mcp.TextContent{Text: "Usa listar_archivos con carpeta=" + c +
			", lee cada archivo con leer_archivo y resume la carpeta en cinco viñetas. Cita la ruta de cada dato."}}},
	}, nil
}

func (a *archivos) promptRevisar(ctx context.Context, req *mcp.GetPromptRequest) (*mcp.GetPromptResult, error) {
	r, err := rutaLocal(req.Params.Arguments["ruta"])
	if err != nil {
		return nil, err
	}
	datos, _, err := a.leerHasta(r, maxLectura)
	if err != nil {
		return nil, err
	}
	return &mcp.GetPromptResult{
		Description: "Revisión de " + r,
		Messages: []*mcp.PromptMessage{
			{Role: "user", Content: &mcp.EmbeddedResource{Resource: &mcp.ResourceContents{
				URI: "archivos://" + r, MIMEType: "text/plain", Text: string(datos)}}},
			{Role: "user", Content: &mcp.TextContent{Text: "Revisa esta nota: qué falta, qué está ambiguo y qué está mal."}},
		},
	}, nil
}
