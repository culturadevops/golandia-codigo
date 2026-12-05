# SALIDA — Curso de Laravel Go (go.laravel.com v0.2.0)

> Generado por `ejecutar_todo.py`. **No se escribe a mano.** Cada lección corre sobre la app que dejó
> la anterior. Las claves (`APP_KEY`) salen como `base64:(oculta)`.

- fecha: `2026-12-04 11:33:22Z`
- `Laravel CLI 0.5.0`
- `go version go1.27.4 linux/amd64`
- `node v24.22.3`
- `PostgreSQL 18.6 (Debian 18.6-1.pgdg13+2)`

## parte1/01_instalar

`bash parte1/01_instalar/demo.sh` · código de salida `0`

```
$ go version && node --version && git --version
go version go1.27.4 linux/amd64
v24.22.3
git version 2.47.3
$ laravel --version
Laravel CLI 0.5.0
$ laravel new inventario --go
Starter app downloaded  7.75s
npm dependencies installed  5.12s
Application compiled  14.82s
Application ready
You can start your local development using:
1. cd inventario
2. laravel migrate
3. laravel dev
New to Laravel? Check out the documentation:
https://laravel.com/go/docs
Build something amazing!
$ grep go.laravel.com go.mod
require go.laravel.com v0.2.0
$ head -3 go.mod
module app

go 1.27
$ ls
AGENTS.md
CLAUDE.md
LICENSE.md
README.md
app
bootstrap
commands
database
events
go.mod
go.sum
handlers
jobs
listeners
main.go
models
node_modules
package-lock.json
package.json
public
resources
routes
services
storage
tests
tsconfig.json
vite.config.ts
```

## parte1/02_estructura

`bash parte1/02_estructura/demo.sh` · código de salida `0`

```
--- main.go
package main

import (
	laravel "go.laravel.com"

	"app/bootstrap"
)

func main() {
	laravel.Run(bootstrap.Options())
}
---
$ grep -n 'Routes:' -A 6 bootstrap/app.go
26:		Routes: laravel.Routes{
27-			Web:      routes.Web,
28-			API:      routes.API,
29-			Channels: routes.Channels,
30-			Health:   "/up",
31-		},
32-		Middleware: func(m *laravel.Middleware, cfg *config.Config) {
--- routes/api.go
package routes

import (
	laravel "go.laravel.com"
	"go.laravel.com/config"
	"go.laravel.com/routing"
	"go.laravel.com/web"
)

func API(route *routing.Router, cfg *config.Config) {
	route.Get("/version", version)
}

func version(*web.Request) *web.Response {
	return web.JSON(map[string]string{"laravel": laravel.Version})
}
---
$ ls routes handlers handlers/welcome models jobs database/migrations
database/migrations:
0001_01_01_000000_create_users_table.go
0001_01_01_000001_create_cache_table.go
0001_01_01_000002_create_jobs_table.go
migrations.go

handlers:
welcome

handlers/welcome:
welcome.go

jobs:
jobs.go

models:
user.go

routes:
api.go
channels.go
web.go
$ find . -name '*.go' -not -path './node_modules/*' | wc -l
26
```

## parte1/03_base_de_datos

`bash parte1/03_base_de_datos/demo.sh` · código de salida `0`

```
$ grep DATABASE_URL .env
DATABASE_URL=postgres://postgres@127.0.0.1/laravel
(apunto DATABASE_URL al Postgres del curso)
$ grep DATABASE_URL .env
DATABASE_URL=postgres://postgres:postgres@gl-clg-pg/inventario
$ laravel migrate
Migrating `0001_01_01_000000_create_users_table`...
Migrating `0001_01_01_000001_create_cache_table`...
Migrating `0001_01_01_000002_create_jobs_table`...
3 migrations ran.
$ laravel migrate:status
Migration                             Batch  Status
0001_01_01_000000_create_users_table  1      ran
0001_01_01_000001_create_cache_table  1      ran
0001_01_01_000002_create_jobs_table   1      ran
$ psql -c "\dt"
             List of relations
 Schema |      Name      | Type  |  Owner   
--------+----------------+-------+----------
 public | cache          | table | postgres
 public | cache_locks    | table | postgres
 public | failed_jobs    | table | postgres
 public | job_batch_jobs | table | postgres
 public | job_batches    | table | postgres
 public | jobs           | table | postgres
 public | migrations     | table | postgres
 public | sessions       | table | postgres
 public | users          | table | postgres
(9 rows)
```

## parte1/04_primera_ruta

`bash parte1/04_primera_ruta/demo.sh` · código de salida `0`

```
--- routes/api.go
func API(route *routing.Router, cfg *config.Config) {
	route.Get("/version", version)

	route.Get("/hola", func(r *web.Request) *web.Response {
		return web.JSON(map[string]string{"hola": "Golandia"})
	})

	route.Get("/hola/{nombre}", func(r *web.Request) *web.Response {
		return web.Text("Hola, " + r.PathValue("nombre") + "\n")
	})
}
---
$ laravel route:list --path=api
Method    URI                 Handler
GET|HEAD  /api/version        routes.version
GET|HEAD  /api/hola           Closure
GET|HEAD  /api/hola/{nombre}  Closure
ANY       /api/{fallback...}  go.laravel.com.notFound
```

## parte1/05_binario

`bash parte1/05_binario/demo.sh` · código de salida `0`

```
$ npm run build 2>&1 | grep -E "built in|error"
✓ built in 237ms
$ go build -o app .
$ ls -l app | awk '{print $5, "bytes"}'
52248233 bytes
$ ./app list | grep -c "^  [a-z]"
47
$ ./app list | grep -E "^  (migrate |queue:work|route:list|make:)"
  migrate               Run the pending migrations
  make:command          Create a command
  make:job              Create a queued job
  make:migration        Create a migration
  queue:work            Process jobs on the queue
  route:list            List registered routes
$ ./app        (en segundo plano, escuchando en :8000)
$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/up
200
$ curl -s localhost:8000/api/version; echo
{"laravel":"0.1.0"}
$ go list -m go.laravel.com
go.laravel.com v0.2.0
$ curl -s localhost:8000/api/hola; echo
{"hola":"Golandia"}
$ curl -s localhost:8000/api/hola/Ana
Hola, Ana
$ curl -s localhost:8000/api/adios; echo
{"message":"Not Found"}
```

## parte2/01_handlers

`bash parte2/01_handlers/demo.sh` · código de salida `0`

```
--- handlers/productos/productos.go
type Producto struct {
	ID     int64  `json:"id"`
	Nombre string `json:"nombre"`
	SKU    string `json:"sku"`
	Stock  int    `json:"stock"`
}

var (
	mu       sync.Mutex
	catalogo = []Producto{
		{ID: 1, Nombre: "Teclado mecánico", SKU: "TEC-001", Stock: 12},
		{ID: 2, Nombre: "Mouse inalámbrico", SKU: "MOU-002", Stock: 3},
		{ID: 3, Nombre: "Monitor 27 pulgadas", SKU: "MON-003", Stock: 0},
	}
)

func Index(r *web.Request) *web.Response {
	mu.Lock()
	defer mu.Unlock()
	return web.JSON(catalogo)
}

func Show(r *web.Request) *web.Response {
	id, err := r.PathInt("producto")
	if err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	defer mu.Unlock()
	for _, p := range catalogo {
		if p.ID == id {
			return web.JSON(p)
		}
	}
	return web.Abort(http.StatusNotFound)
---
--- routes/api.go
func API(route *routing.Router, cfg *config.Config) {
	route.Get("/version", version)

	route.Get("/productos", productos.Index).Name("productos.index")
	route.Get("/productos/{producto}", productos.Show).Name("productos.show")
}
---
$ laravel route:list --path=api/productos
Method    URI                        Name             Handler
GET|HEAD  /api/productos             productos.index  productos.Index
GET|HEAD  /api/productos/{producto}  productos.show   productos.Show
$ curl -s localhost:8000/api/productos; echo
[{"id":1,"nombre":"Teclado mecánico","sku":"TEC-001","stock":12},{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":3},{"id":3,"nombre":"Monitor 27 pulgadas","sku":"MON-003","stock":0}]
$ curl -s localhost:8000/api/productos/2; echo
{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":3}
$ curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/99
{"message":"Not Found"} [404]
$ curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/abc
{"message":"Not Found"} [404]
```

## parte2/02_parametros

`bash parte2/02_parametros/demo.sh` · código de salida `0`

```
--- routes/api.go
	route.Get("/productos", productos.Index).Name("productos.index")
	route.Get("/productos/{producto}", productos.Show).Name("productos.show").
		Where("producto", routing.Number)
---
--- handlers/productos/productos.go
)

// Filtros llega por la cadena de consulta: /api/productos?q=mo&max_stock=5
type Filtros struct {
	Q        string `json:"q"`
	MaxStock *int   `json:"max_stock"`
}

func (f *Filtros) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.MaxStock, rule.Min(0)),
	)
}

func Index(r *web.Request) *web.Response {
	var f Filtros
	if err := r.QueryInto(&f); err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	defer mu.Unlock()
	lista := []Producto{}
	for _, p := range catalogo {
		if f.Q != "" && !strings.Contains(strings.ToLower(p.Nombre), strings.ToLower(f.Q)) {
			continue
		}
		if f.MaxStock != nil && p.Stock > *f.MaxStock {
			continue
		}
		lista = append(lista, p)
	}
	return web.JSON(lista)
}

func Show(r *web.Request) *web.Response {
---
$ curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/abc
{"message":"Not Found"} [404]
$ curl -s "localhost:8000/api/productos?q=mo"; echo
[{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":3},{"id":3,"nombre":"Monitor 27 pulgadas","sku":"MON-003","stock":0}]
$ curl -s "localhost:8000/api/productos?max_stock=5"; echo
[{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":3},{"id":3,"nombre":"Monitor 27 pulgadas","sku":"MON-003","stock":0}]
$ curl -s "localhost:8000/api/productos?max_stock=-1"; echo
[{"id":1,"nombre":"Teclado mecánico","sku":"TEC-001","stock":12},{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":3},{"id":3,"nombre":"Monitor 27 pulgadas","sku":"MON-003","stock":0}]
$ curl -s "localhost:8000/api/productos?max_stock=muchos"; echo
[{"id":1,"nombre":"Teclado mecánico","sku":"TEC-001","stock":12},{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":3},{"id":3,"nombre":"Monitor 27 pulgadas","sku":"MON-003","stock":0}]
```

## parte2/03_recurso

`bash parte2/03_recurso/demo.sh` · código de salida `0`

```
--- routes/api.go
	route.Where("producto", routing.Number).Resource("productos", routing.Resource{
		Index:   productos.Index,
		Store:   productos.Store,
		Show:    productos.Show,
		Destroy: productos.Destroy,
	})
---
--- handlers/productos/productos.go
// NuevoProducto es lo que acepta Store. Sin reglas todavía: la validación llega en la parte 4.
type NuevoProducto struct {
	Nombre string `json:"nombre"`
	SKU    string `json:"sku"`
	Stock  int    `json:"stock"`
}

func Store(r *web.Request) *web.Response {
	form, err := r.Bind[NuevoProducto]()
	if err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	p := Producto{ID: siguiente, Nombre: form.Nombre, SKU: form.SKU, Stock: form.Stock}
	siguiente++
	catalogo = append(catalogo, p)
	mu.Unlock()
	link, err := urls.Route(r, "productos.show", "producto", p.ID)
	if err != nil {
		return web.Fail(err)
	}
	return web.Created(p).WithHeader("Location", link)
}

func Destroy(r *web.Request) *web.Response {
	id, err := r.PathInt("producto")
	if err != nil {
		return web.Fail(err)
	}
	mu.Lock()
	defer mu.Unlock()
	for i, p := range catalogo {
		if p.ID == id {
			catalogo = append(catalogo[:i], catalogo[i+1:]...)
			return web.NoContent()
		}
	}
	return web.Abort(http.StatusNotFound)
}
---
$ laravel route:list --path=api/productos
Method    URI                        Name               Handler
GET|HEAD  /api/productos             productos.index    productos.Index
POST      /api/productos             productos.store    productos.Store
GET|HEAD  /api/productos/{producto}  productos.show     productos.Show
DELETE    /api/productos/{producto}  productos.destroy  productos.Destroy
$ curl -s -i -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Audífonos","sku":"AUD-004","stock":7}' | grep -iE '^(HTTP|location|content-type)|^\{'
HTTP/1.1 201 Created
Content-Type: application/json
Location: http://localhost:8000/api/productos/4
{"id":4,"nombre":"Audífonos","sku":"AUD-004","stock":7}
$ curl -s localhost:8000/api/productos/4; echo
{"id":4,"nombre":"Audífonos","sku":"AUD-004","stock":7}
$ curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8000/api/productos/4
204
$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/api/productos/4
404
$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Cable","stock":"diez"}'
{"message":"The stock field must be an integer.","errors":{"stock":["The stock field must be an integer."]}} [422]
```

## parte2/04_vista

`bash parte2/04_vista/demo.sh` · código de salida `0`

```
--- routes/web.go
func Web(route *routing.Router, cfg *config.Config) {
	route.Get("/", welcome.Show)
	route.Get("/productos", productos.Pagina).Name("productos.pagina")
---
--- handlers/productos/productos.go
// Pagina es la misma lista en HTML, con la vista resources/views/productos.html.
func Pagina(r *web.Request) *web.Response {
	mu.Lock()
	defer mu.Unlock()
	return web.View("productos", map[string]any{"Productos": catalogo})
}
---
--- resources/views/productos.html
<!doctype html>
<html lang="es">
<body>
<h1>Inventario ({{len .Productos}} productos)</h1>
<ul>
{{range .Productos}}
  <li>{{.Nombre}} · {{.SKU}} · {{if eq .Stock 0}}agotado{{else}}{{.Stock}} en stock{{end}}</li>
{{else}}
  <li>No hay productos.</li>
{{end}}
</ul>
</body>
</html>
---
$ curl -s localhost:8000/productos | grep -E '<h1>|<li>'
<h1>Inventario (3 productos)</h1>
  <li>Teclado mecánico · TEC-001 · 12 en stock</li>
  <li>Mouse inalámbrico · MOU-002 · 3 en stock</li>
  <li>Monitor 27 pulgadas · MON-003 · agotado</li>
$ curl -s -o /dev/null -w '%{http_code}\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"<b>Oferta</b>","sku":"OFE-005","stock":1}'
201
$ curl -s localhost:8000/productos | grep -E 'OFE'
  <li>&lt;b&gt;Oferta&lt;/b&gt; · OFE-005 · 1 en stock</li>
$ curl -s -D - -o /dev/null localhost:8000/productos | grep -iE '^(HTTP|content-type|set-cookie)' | cut -c1-60
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8
Set-Cookie: XSRF-TOKEN=eyJpdiI6InhoK3htZjdTNmJiQmRRaDQ4a0xnM
Set-Cookie: laravel_session=eyJpdiI6IjR0ZTJ2NzJNaWVtUlNaMWpT
```

## parte3/01_migracion

`bash parte3/01_migracion/demo.sh` · código de salida `0`

```
$ laravel make:migration create_productos_table
Migration created at `database/migrations/2026_12_04_113154_create_productos_table.go`.
(lo que genera)
--- database/migrations/2026_12_04_113154_create_productos_table.go
package migrations

import (
	"context"

	"go.laravel.com/schema"
)

func createProductosTable(ctx context.Context) error {
	return schema.Create(ctx, "productos", func(table *schema.Blueprint) {
		table.ID()
		table.Timestamps()
	})
}
---
$ tail -3 database/migrations/migrations.go
	{Name: "0001_01_01_000002_create_jobs_table", Run: createJobsTable},
	{Name: "2026_12_04_113154_create_productos_table", Run: createProductosTable},
}
(con nuestras columnas)
--- database/migrations/2026_12_04_113154_create_productos_table.go
func createProductosTable(ctx context.Context) error {
	return schema.Create(ctx, "productos", func(table *schema.Blueprint) {
		table.ID()
		table.String("nombre")
		table.String("sku").Unique()
		table.Integer("stock").Default(0)
		table.Decimal("precio", 10, 2)
		table.Timestamps()
	})
}
---
$ laravel migrate
Migrating `2026_12_04_113154_create_productos_table`...
1 migration ran.
$ psql -c "\d productos"
                                          Table "public.productos"
   Column   |              Type              | Collation | Nullable |                Default                
------------+--------------------------------+-----------+----------+---------------------------------------
 id         | bigint                         |           | not null | nextval('productos_id_seq'::regclass)
 nombre     | character varying(255)         |           | not null | 
 sku        | character varying(255)         |           | not null | 
 stock      | integer                        |           | not null | 0
 precio     | numeric(10,2)                  |           | not null | 
 created_at | timestamp(6) without time zone |           |          | 
 updated_at | timestamp(6) without time zone |           |          | 
Indexes:
    "productos_pkey" PRIMARY KEY, btree (id)
    "productos_sku_unique" UNIQUE CONSTRAINT, btree (sku)
```

## parte3/02_modelo

`bash parte3/02_modelo/demo.sh` · código de salida `0`

```
--- models/producto.go
// Producto es una fila de la tabla productos. El nombre de la tabla y de cada columna salen del
// nombre del struct y de sus campos, en snake_case y en plural.
type Producto struct {
	ID        int64           `json:"id"`
	Nombre    string          `json:"nombre"`
	SKU       string          `json:"sku"`
	Stock     int             `json:"stock" db:",default"`
	Precio    numeric.Decimal `json:"precio"`
	CreatedAt time.Time       `json:"created_at"`
	UpdatedAt time.Time       `json:"updated_at"`
}
---
--- handlers/productos/productos.go
func Index(r *web.Request) *web.Response {
	lista, err := model.Query[models.Producto]().OrderBy("id").Get(r)
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(lista)
}

func Show(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(p)
}
---
$ curl -s localhost:8000/api/productos; echo
[]
$ curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Teclado mecánico","sku":"TEC-001","stock":12,"precio":"49.90"}'; echo
{"id":1,"nombre":"Teclado mecánico","sku":"TEC-001","stock":12,"precio":"49.90","created_at":"2026-12-04T11:31:58.613352Z","updated_at":"2026-12-04T11:31:58.613352Z"}
$ curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Mouse inalámbrico","sku":"MOU-002","precio":"19.99"}'; echo
{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":0,"precio":"19.99","created_at":"2026-12-04T11:31:58.62369Z","updated_at":"2026-12-04T11:31:58.62369Z"}
$ curl -s localhost:8000/api/productos/2; echo
{"id":2,"nombre":"Mouse inalámbrico","sku":"MOU-002","stock":0,"precio":"19.99","created_at":"2026-12-04T11:31:58.62369Z","updated_at":"2026-12-04T11:31:58.62369Z"}
$ psql -c "select id, nombre, sku, stock, precio from productos"
 id |      nombre       |   sku   | stock | precio 
----+-------------------+---------+-------+--------
  1 | Teclado mecánico  | TEC-001 |    12 |  49.90
  2 | Mouse inalámbrico | MOU-002 |     0 |  19.99
(2 rows)

$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Otro teclado","sku":"TEC-001","precio":"10"}'
{"error":"*db.QueryError","message":"ERROR: duplicate key value violates unique constraint \"productos_sku_unique\" (SQLSTATE 23505) (SQL: insert into \"productos\" (\"created_at\", \"nombre\", \"precio\", \"sku\", \"updated_at\") values ($1, $2, $3, $4, $5) returning *)"} [500]
$ curl -s -o /dev/null -w "%{http_code}\n" -X DELETE localhost:8000/api/productos/2
204
$ curl -s -w " [%{http_code}]\n" localhost:8000/api/productos/2
{"message":"db: no row in productos matched the query"} [404]
```

## parte3/03_seeder

`bash parte3/03_seeder/demo.sh` · código de salida `0`

```
--- database/seeders/seeders.go
var All = []laravel.Seeder{
	{Name: "database", Run: database},
	{Name: "productos", Run: productos},
}
---
--- database/seeders/seeders.go

// productos deja un inventario de ejemplo. Corre dentro de la transacción de db:seed:
// si una fila falla, no queda ninguna.
func productos(ctx context.Context) error {
	lista := []models.Producto{
		{Nombre: "Teclado mecánico", SKU: "TEC-001", Stock: 12, Precio: numeric.MustParse("49.90")},
		{Nombre: "Mouse inalámbrico", SKU: "MOU-002", Stock: 3, Precio: numeric.MustParse("19.99")},
		{Nombre: "Monitor 27 pulgadas", SKU: "MON-003", Stock: 0, Precio: numeric.MustParse("229.00")},
		{Nombre: "Audífonos", SKU: "AUD-004", Stock: 7, Precio: numeric.MustParse("35.50")},
		{Nombre: "Cable USB-C", SKU: "CAB-005", Stock: 40, Precio: numeric.MustParse("6.25")},
	}
	for i := range lista {
		if err := model.Create(ctx, &lista[i]); err != nil {
			return err
		}
	}
	return nil
}
---
$ laravel migrate:fresh --seed
Dropping all tables...
Migrating `0001_01_01_000000_create_users_table`...
Migrating `0001_01_01_000001_create_cache_table`...
Migrating `0001_01_01_000002_create_jobs_table`...
Migrating `2026_12_04_113154_create_productos_table`...
4 migrations ran.
database  143.8ms
productos  1.4ms
Database seeded.
$ psql -c "select id, nombre, sku, stock, precio from productos order by id"
 id |       nombre        |   sku   | stock | precio 
----+---------------------+---------+-------+--------
  1 | Teclado mecánico    | TEC-001 |    12 |  49.90
  2 | Mouse inalámbrico   | MOU-002 |     3 |  19.99
  3 | Monitor 27 pulgadas | MON-003 |     0 | 229.00
  4 | Audífonos           | AUD-004 |     7 |  35.50
  5 | Cable USB-C         | CAB-005 |    40 |   6.25
(5 rows)
```

## parte3/04_consultas

`bash parte3/04_consultas/demo.sh` · código de salida `0`

```
--- handlers/productos/consultas.go
// Index lista los productos de 2 en 2, con los filtros que lleguen.
func Index(r *web.Request) *web.Response {
	var f Filtros
	if err := r.QueryInto(&f); err != nil {
		return web.Fail(err)
	}
	q := model.Query[models.Producto]().OrderBy("id")
	if f.Q != "" {
		q = q.WhereLike("nombre", "%"+f.Q+"%", false)
	}
	if f.MaxStock != nil {
		q = q.WhereLe("stock", *f.MaxStock)
	}
	pagina, err := q.Paginate(r, r.Page(2))
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(pagina)
}
---
$ curl -s localhost:8000/api/productos | jq -c "{total, current_page, last_page, per_page, data: [.data[].sku]}"
{"total":5,"current_page":1,"last_page":3,"per_page":2,"data":["TEC-001","MOU-002"]}
$ curl -s "localhost:8000/api/productos?page=3" | jq -c "{current_page, data: [.data[].sku]}"
{"current_page":3,"data":["CAB-005"]}
$ curl -s "localhost:8000/api/productos?q=MO" | jq -c "{total, data: [.data[].nombre]}"
{"total":2,"data":["Mouse inalámbrico","Monitor 27 pulgadas"]}
$ curl -s "localhost:8000/api/productos?max_stock=5" | jq -c "{total, data: [.data[] | {sku, stock}]}"
{"total":2,"data":[{"sku":"MOU-002","stock":3},{"sku":"MON-003","stock":0}]}
$ curl -s localhost:8000/api/productos | jq -c "del(.data, .links)"
{"current_page":1,"first_page_url":"http://localhost:8000/api/productos?page=1","from":1,"last_page":3,"last_page_url":"http://localhost:8000/api/productos?page=3","next_page_url":"http://localhost:8000/api/productos?page=2","path":"http://localhost:8000/api/productos","per_page":2,"prev_page_url":null,"to":2,"total":5}
```

## parte3/05_transaccion

`bash parte3/05_transaccion/demo.sh` · código de salida `0`

```
--- handlers/productos/vender.go
// Vender descuenta stock dentro de una transacción: si el stock queda negativo,
// la función devuelve un error y PostgreSQL deshace el descuento.
func Vender(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	venta, err := r.Bind[Venta]()
	if err != nil {
		return web.Fail(err)
	}
	err = db.Transaction(r, func(ctx context.Context) error {
		if err := model.Decrement(ctx, &p, "stock", venta.Cantidad); err != nil {
			return err
		}
		if p.Stock < 0 {
			return errSinStock
		}
		return nil
	})
	if errors.Is(err, errSinStock) {
		return web.JSON(map[string]string{"error": errSinStock.Error()}).WithStatus(http.StatusConflict)
	}
	if err != nil {
		return web.Fail(err)
	}
	return web.JSON(p)
---
--- routes/api.go
	route.Post("/productos/{producto}/vender", productos.Vender).Name("productos.vender")
---
$ curl -s -X POST localhost:8000/api/productos/2/vender -H 'Content-Type: application/json' -d '{"cantidad":2}' | jq -c '{sku, stock}'
{"sku":"MOU-002","stock":1}
$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos/2/vender -H 'Content-Type: application/json' -d '{"cantidad":5}'
{"error":"no hay stock suficiente"} [409]
$ psql -c "select sku, stock from productos where id = 2"
   sku   | stock 
---------+-------
 MOU-002 |     1
(1 row)
```

## parte4/01_reglas

`bash parte4/01_reglas/demo.sh` · código de salida `0`

```
--- handlers/productos/productos.go
// NuevoProducto es lo que acepta Store, con sus reglas.
type NuevoProducto struct {
	Nombre string          `json:"nombre"`
	SKU    string          `json:"sku" transform:"uppercase"`
	Stock  int             `json:"stock"`
	Precio numeric.Decimal `json:"precio"`
}

func (f *NuevoProducto) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Nombre, rule.Required, rule.Max(100)),
		rule.Field(&f.SKU, rule.Required, rule.Max(20), model.Unique[models.Producto]()),
		rule.Field(&f.Stock, rule.Min(0)),
		rule.Field(&f.Precio, rule.Required, rule.Decimal(2), rule.Min(0)),
	)
}

func Store(r *web.Request) *web.Response {
---
$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{}'
{"message":"The nombre field is required. (and 2 more errors)","errors":{"nombre":["The nombre field is required."],"sku":["The sku field is required."],"precio":["The precio field is required."]}} [422]
$ curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Otro teclado","sku":"tec-001","precio":"10"}' | jq .
{
  "message": "The sku has already been taken. (and 1 more error)",
  "errors": {
    "sku": [
      "The sku has already been taken."
    ],
    "precio": [
      "The precio field must have 2 decimal places."
    ]
  }
}
$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Webcam","sku":"web-006","precio":"24.00"}'
{"id":6,"nombre":"Webcam","sku":"WEB-006","stock":0,"precio":"24.00","created_at":"2026-12-04T11:32:07.710443Z","updated_at":"2026-12-04T11:32:07.710443Z"} [201]
$ curl -s -X POST localhost:8000/api/productos/2/vender -H 'Content-Type: application/json' -d '{"cantidad":-10}'; echo
{"message":"The cantidad field must be at least 1.","errors":{"cantidad":["The cantidad field must be at least 1."]}}
```

## parte4/02_mensajes

`bash parte4/02_mensajes/demo.sh` · código de salida `0`

```
--- handlers/productos/productos.go
func (f *NuevoProducto) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Nombre,
			rule.Required.Message("Falta el :attribute."),
			rule.Max(100).Message("El :attribute admite :max caracteres como máximo."),
		),
		rule.Field(&f.SKU,
			rule.Required.Message("Falta el :attribute."),
			rule.Max(20).Message("El :attribute admite :max caracteres como máximo."),
			model.Unique[models.Producto]().Message("Ya existe un producto con ese :attribute."),
		).Label("código SKU"),
		rule.Field(&f.Stock,
			rule.Min(0).Message("El :attribute no puede ser negativo."),
		).Invalid("El stock tiene que ser un número entero."),
		rule.Field(&f.Precio,
			rule.Required.Message("Falta el :attribute."),
			rule.Decimal(2).Message("El :attribute lleva :decimal decimales, como 19.90."),
			rule.Min(0).Message("El :attribute no puede ser negativo."),
		),
	)
}
---
$ curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{}' | jq .errors
{
  "nombre": [
    "Falta el nombre."
  ],
  "sku": [
    "Falta el código SKU."
  ],
  "precio": [
    "Falta el precio."
  ]
}
$ curl -s -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Otro teclado","sku":"tec-001","stock":"diez","precio":"10"}' | jq .
{
  "message": "Ya existe un producto con ese código SKU. (and 2 more errors)",
  "errors": {
    "sku": [
      "Ya existe un producto con ese código SKU."
    ],
    "stock": [
      "El stock tiene que ser un número entero."
    ],
    "precio": [
      "El precio lleva 2 decimales, como 19.90."
    ]
  }
}
```

## parte4/03_patch

`bash parte4/03_patch/demo.sh` · código de salida `0`

```
--- handlers/productos/editar.go
// EditarProducto acepta solo lo que el cliente quiera cambiar. Un campo que no llega
// queda con Present en false y no se toca.
type EditarProducto struct {
	Nombre validation.Sometimes[string]          `json:"nombre"`
	Precio validation.Sometimes[numeric.Decimal] `json:"precio"`
}

func (f *EditarProducto) Rules() validation.Rules {
	return validation.For(f,
		rule.Field(&f.Nombre, rule.Required, rule.Max(100)),
		rule.Field(&f.Precio, rule.Required, rule.Decimal(2), rule.Min(0)),
	)
}

func Update(r *web.Request) *web.Response {
	p, err := model.FromRoute[models.Producto](r, "producto")
	if err != nil {
		return web.Fail(err)
	}
	form, err := r.Validate[EditarProducto]()
	if err != nil {
		return web.Fail(err)
	}
	if err := model.Update(r, &p, db.Values{"nombre": form.Nombre, "precio": form.Precio}); err != nil {
		return web.Fail(err)
	}
	return web.JSON(p)
}
---
$ curl -s localhost:8000/api/productos/4 | jq -c "{nombre, precio, updated_at}"
{"nombre":"Audífonos","precio":"35.50","updated_at":"2026-12-04T11:32:01.005334Z"}
$ curl -s -X PATCH localhost:8000/api/productos/4 -H 'Content-Type: application/json' -d '{"precio":"32.00"}' | jq -c '{nombre, precio, updated_at}'
{"nombre":"Audífonos","precio":"32.00","updated_at":"2026-12-04T11:32:12.071815Z"}
$ curl -s -X PATCH localhost:8000/api/productos/4 -H 'Content-Type: application/json' -d '{"nombre":""}'; echo
{"message":"The nombre field is required.","errors":{"nombre":["The nombre field is required."]}}
$ curl -s -X PATCH localhost:8000/api/productos/4 -H 'Content-Type: application/json' -d '{}' | jq -c '{nombre, precio, updated_at}'
{"nombre":"Audífonos","precio":"32.00","updated_at":"2026-12-04T11:32:12.071815Z"}
```

## parte4/04_tokens

`bash parte4/04_tokens/demo.sh` · código de salida `0`

```
$ laravel make:migration add_api_token_to_users_table
Migration created at `database/migrations/2026_12_04_113212_add_api_token_to_users_table.go`.
--- database/migrations/2026_12_04_113212_add_api_token_to_users_table.go
func addApiTokenToUsersTable(ctx context.Context) error {
	return schema.Alter(ctx, "users", func(table *schema.Blueprint) {
		table.String("api_token").Nullable().Unique()
	})
}
---
$ grep -n APIToken models/user.go
17:	APIToken        *string    `json:"-" db:"api_token"`
--- handlers/tokens/tokens.go
	form, err := r.Validate[Credenciales]()
	if err != nil {
		return web.Fail(err)
	}
	user, err := model.Query[models.User]().WhereEq("email", form.Email).First(r)
	if err != nil && !db.IsNotFound(err) {
		return web.Fail(err)
	}
	if err != nil || !hash.Check(form.Password, user.Password) {
		return web.JSON(map[string]string{"error": "credenciales inválidas"}).WithStatus(http.StatusUnauthorized)
	}
	token := rand.Text() // 26 caracteres al azar; se entrega una vez y se guarda solo su SHA-256
	sum := sha256.Sum256([]byte(token))
	if err := model.Update(r, &user, db.Values{"api_token": hex.EncodeToString(sum[:])}); err != nil {
		return web.Fail(err)
	}
	return web.Created(map[string]string{"token": token})
}
---
$ laravel migrate
Migrating `2026_12_04_113212_add_api_token_to_users_table`...
1 migration ran.
$ psql -c "select id, email, left(password, 7) as password, api_token from users"
 id |      email       | password | api_token 
----+------------------+----------+-----------
  1 | test@example.com | $2y$12$  | 
(1 row)

$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{"email":"test@example.com","password":"otra"}'
{"error":"credenciales inválidas"} [401]
$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{"email":"Test@Example.com","password":"password"}'
{"token":"4WENHMFAU3SF7MV7DQGO5O2FRK"} [201]
$ psql -c "select id, email, api_token from users"
 id |      email       |                            api_token                             
----+------------------+------------------------------------------------------------------
  1 | test@example.com | 7ae4125840b7c92d2ba62872fa7cb1254349424340ee5ff4ea70a37535ed5a5d
(1 row)
```

## parte4/05_guardia

`bash parte4/05_guardia/demo.sh` · código de salida `0`

```
--- handlers/apitokens/apitokens.go
func User(r *web.Request) (*models.User, error) {
	token := r.BearerToken()
	if token == "" {
		return nil, nil
	}
	sum := sha256.Sum256([]byte(token))
	user, err := model.Query[models.User]().WhereEq("api_token", hex.EncodeToString(sum[:])).First(r)
	return auth.Found(&user, err)
}
---
--- routes/api.go
	// Leer es público.
	publico := route.Where("producto", routing.Number)
	publico.Resource("productos", routing.Resource{
		Index: productos.Index,
		Show:  productos.Show,
	})

	// Escribir pide un token.
	privado := route.Where("producto", routing.Number).Middleware(auth.Via(apitokens.User))
	privado.Resource("productos", routing.Resource{
		Store:   productos.Store,
		Update:  productos.Update,
		Destroy: productos.Destroy,
	})
	privado.Post("/productos/{producto}/vender", productos.Vender).Name("productos.vender")
	privado.Get("/yo", func(r *web.Request) *web.Response {
		return web.JSON(r.User[models.User]())
	})
}
---
$ laravel route:list --path=api | grep -E "Method|productos|yo"
Method     URI                               Name               Handler
GET|HEAD   /api/productos                    productos.index    productos.Index
GET|HEAD   /api/productos/{producto}         productos.show     productos.Show
POST       /api/productos                    productos.store    productos.Store
PUT|PATCH  /api/productos/{producto}         productos.update   productos.Update
DELETE     /api/productos/{producto}         productos.destroy  productos.Destroy
POST       /api/productos/{producto}/vender  productos.vender   productos.Vender
GET|HEAD   /api/yo                                              Closure
$ curl -s -o /dev/null -w "%{http_code}\n" localhost:8000/api/productos/1
200
$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos -H 'Content-Type: application/json' -d '{"nombre":"Hub USB","sku":"HUB-007","precio":"15.00"}'
{"message":"Unauthenticated."} [401]
$ TOKEN=$(curl -s -X POST localhost:8000/api/tokens -H 'Content-Type: application/json' -d '{"email":"test@example.com","password":"password"}' | jq -r .token)
$ curl -s -H "Authorization: Bearer $TOKEN" localhost:8000/api/yo | jq -c "{id, name, email}"
{"id":1,"name":"Test User","email":"test@example.com"}
$ curl -s -X POST localhost:8000/api/productos -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"nombre":"Hub USB","sku":"HUB-007","precio":"15.00"}' | jq -c '{id, sku, precio}'
{"id":7,"sku":"HUB-007","precio":"15.00"}
$ curl -s -w " [%{http_code}]\n" -H "Authorization: Bearer token-inventado" localhost:8000/api/yo
{"message":"Unauthenticated."} [401]
```

## parte5/01_cola

`bash parte5/01_cola/demo.sh` · código de salida `0`

```
$ laravel make:migration create_avisos_table
Migration created at `database/migrations/2026_12_04_113217_create_avisos_table.go`.
$ laravel make:job AvisarStockBajo
Job created at `jobs/avisar_stock_bajo.go`.
--- jobs/avisar_stock_bajo.go
// AvisarStockBajo deja un aviso cuando a un producto le quedan pocas unidades. Con queue:"model"
// la cola guarda solo el id del producto, y el worker vuelve a leer la fila antes de Handle.
type AvisarStockBajo struct {
	Producto models.Producto `queue:"model"`
}

func (j AvisarStockBajo) Handle(ctx context.Context) error {
	aviso := models.Aviso{
		ProductoID: j.Producto.ID,
		Mensaje:    fmt.Sprintf("Quedan %d unidades de %s", j.Producto.Stock, j.Producto.SKU),
	}
	return model.Create(ctx, &aviso)
}
---
$ cat jobs/jobs.go
package jobs

var All = []any{
	AvisarStockBajo{},
}
--- handlers/productos/vender.go
	if p.Stock < stockMinimo {
		if _, err := queue.Dispatch(r, jobs.AvisarStockBajo{Producto: p}); err != nil {
			return web.Fail(err)
		}
	}
	return web.JSON(p)
---
$ laravel migrate
Migrating `2026_12_04_113217_create_avisos_table`...
1 migration ran.
$ TOKEN=...   (como en la parte 4)
$ curl -s -X POST localhost:8000/api/productos/4/vender -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"cantidad":5}' | jq -c '{sku, stock}'
{"sku":"AUD-004","stock":2}
$ psql -c "select id, queue, attempts from jobs"
 id |  queue  | attempts 
----+---------+----------
  1 | default |        0
(1 row)

$ psql -Atc "select payload from jobs" | jq -c .
{"version":1,"id":"01a240d3-a965-7b1e-9852-43dad154ea52","job":"app/jobs.AvisarStockBajo","data":{"Producto":4},"dispatched_at":1796383943}
$ ./app queue:work --stop-when-empty
Processing jobs from `database:default`. Press Ctrl+C to stop.
jobs.AvisarStockBajo  3.1ms
$ psql -c "select id, producto_id, mensaje from avisos"
 id | producto_id |           mensaje            
----+-------------+------------------------------
  1 |           4 | Quedan 2 unidades de AUD-004
(1 row)

$ psql -c "select count(*) as en_cola from jobs"
 en_cola 
---------
       0
(1 row)
```

## parte5/02_tareas

`bash parte5/02_tareas/demo.sh` · código de salida `0`

```
--- handlers/productos/resumen.go
// Resumen hace cuatro consultas a la vez, cada una en su goroutine, con task.Run.
// Si una falla, las demás se cancelan por su ctx.
func Resumen(r *web.Request) *web.Response {
	var productos, agotados, avisos int
	var unidades int64
	err := task.Run(r,
		func(ctx context.Context) (err error) {
			productos, err = model.Query[models.Producto]().Count(ctx)
			return err
		},
		func(ctx context.Context) (err error) {
			agotados, err = model.Query[models.Producto]().WhereEq("stock", 0).Count(ctx)
			return err
		},
		func(ctx context.Context) (err error) {
			unidades, err = model.Query[models.Producto]().Sum[int64](ctx, "stock")
			return err
		},
		func(ctx context.Context) (err error) {
			avisos, err = db.Table("avisos").Count(ctx)
			return err
		},
	)
	if err != nil {
		return web.Fail(err)
---
--- routes/api.go
	publico.Get("/productos/resumen", productos.Resumen).Name("productos.resumen")
---
$ curl -s localhost:8000/api/productos/resumen | jq .
{
  "productos": 7,
  "agotados": 3,
  "unidades": 55,
  "avisos": 1,
  "valor_inventario": "932.79"
}
```

## parte5/03_workflow

`bash parte5/03_workflow/demo.sh` · código de salida `0`

```
$ laravel make:migration create_workflow_tables
Migration created at `database/migrations/2026_12_04_113225_create_workflow_tables.go`.
--- database/migrations/2026_12_04_113225_create_workflow_tables.go
func createWorkflowTables(ctx context.Context) error {
	return workflow.CreateTables(ctx)
}
---
--- workflows/reabastecer.go
func (w Reabastecer) Handle(run *workflow.Run) (Resultado, error) {
	pedido, err := run.Step("pedir al proveedor", w.pedir)
	if err != nil {
		return Resultado{}, err
	}
	run.SetAttribute("pedido", pedido)
	if err := run.Sleep(3*time.Second, workflow.Named("esperar la entrega")); err != nil {
		return Resultado{}, err
	}
	stock, err := run.Step("recibir la mercancía", w.recibir)
	if err != nil {
		return Resultado{}, err
	}
	return Resultado{Pedido: pedido, Stock: stock}, nil
}

---
$ grep -n "workflows" bootstrap/app.go
22:	"app/workflows"
52:		Workflows: workflows.All,
$ laravel migrate
Migrating `2026_12_04_113225_create_workflow_tables`...
1 migration ran.
$ TOKEN=...   (como en la parte 4)
$ curl -s -w ' [%{http_code}]\n' -X POST localhost:8000/api/productos/3/reabastecer -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"cantidad":20}'
{"corrida":"01a240d3-bef9-725a-926e-61eebe218794"} [202]
$ ./app queue:work --stop-when-empty
Processing jobs from `database:default`. Press Ctrl+C to stop.
laravel.workflow.advance  10.2ms
$ ./app workflow:show 01a240d3-bef9-725a-926e-61eebe218794
Run       01a240d3-bef9-725a-926e-61eebe218794
Workflow  workflows.Reabastecer
Status    waiting
Queue     database:default
Input     {"producto_id":3,"cantidad":20}
Attribute pedido=PED-3-20
Started   2026-12-04 11:32:28
Wakes     2026-12-04 11:32:31

Kind   Name                Status     Tries  Took   Error
step   pedir al proveedor  completed  1      0.0ms
sleep  esperar la entrega  pending
(el worker ya terminó; la espera sigue guardada en la base. Tres segundos después, otro worker:)
$ ./app queue:work --stop-when-empty
Processing jobs from `database:default`. Press Ctrl+C to stop.
laravel.workflow.advance  10.1ms
$ ./app workflow:show 01a240d3-bef9-725a-926e-61eebe218794
Run       01a240d3-bef9-725a-926e-61eebe218794
Workflow  workflows.Reabastecer
Status    completed
Queue     database:default
Input     {"producto_id":3,"cantidad":20}
Attribute pedido=PED-3-20
Started   2026-12-04 11:32:28
Finished  2026-12-04 11:32:32
Output    {"pedido":"PED-3-20","stock":20}

Kind   Name                  Status     Tries  Took   Error
step   pedir al proveedor    completed  1      0.0ms
sleep  esperar la entrega    completed         4.04s
step   recibir la mercancía  completed  1      1.5ms
$ ./app workflow:list
ID                                    Workflow               Status     Started at
01a240d3-bef9-725a-926e-61eebe218794  workflows.Reabastecer  completed  2026-12-04 11:32:28
$ curl -s localhost:8000/api/productos/3 | jq -c "{sku, stock}"
{"sku":"MON-003","stock":20}
```

## parte5/04_programar

`bash parte5/04_programar/demo.sh` · código de salida `0`

```
--- commands/schedule.go
func Schedule(ctx context.Context, s *schedule.Schedule) {
	// Lo que recomienda la guía de workflows: rescatar corridas varadas y limpiar las viejas.
	s.Command("workflow:recover").EveryFiveMinutes()
	s.Command("workflow:prune").Daily()

	// Una función nuestra: cuenta los productos agotados y lo deja en el log.
	s.Call("contar-agotados", func(ctx context.Context) error {
		n, err := model.Query[models.Producto]().WhereEq("stock", 0).Count(ctx)
		if err != nil {
			return err
		}
		slog.InfoContext(ctx, "productos agotados", "total", n)
		return nil
	}).Hourly()
}
---
$ laravel schedule:list
Task              Schedule     Next run (UTC)
workflow:recover  */5 * * * *  2026-12-04 11:35:00
workflow:prune    0 0 * * *    2026-12-05 00:00:00
contar-agotados   0 * * * *    2026-12-04 12:00:00
$ laravel list | grep -E "^  schedule:"
  schedule:clear-cache  Clear scheduled task overlap locks
  schedule:interrupt    Interrupt the current scheduler run
  schedule:list         List scheduled tasks
  schedule:run          Run due scheduled tasks
  schedule:work         Run the scheduler every minute
```

## parte6/01_pruebas

`bash parte6/01_pruebas/demo.sh` · código de salida `0`

```
--- tests/feature/productos_test.go

func TestCrearGuardaElSKUEnMayusculas(t *testing.T) {
	client := tests.New(t)
	user := client.Create(factories.User)
	client.ActingAs(&user).PostJSON("/api/productos", map[string]any{"nombre": "Hub USB", "sku": "hub-007", "precio": "15.00"}).
		AssertStatus(201).
		AssertJSONPath("sku", "HUB-007")
	client.AssertDatabaseHas("productos", db.Values{"sku": "HUB-007"})
}

func TestVenderConStockBajoEncolaUnAviso(t *testing.T) {
	client := tests.New(t)
	cola := queuetest.New(client)
	user := client.Create(factories.User)
	p := models.Producto{Nombre: "Mouse", SKU: "MOU-002", Stock: 6, Precio: numeric.MustParse("19.99")}
	if err := model.Create(client.Context(), &p); err != nil {
		t.Fatal(err)
	}
	client.ActingAs(&user).PostJSON(fmt.Sprintf("/api/productos/%d/vender", p.ID), map[string]any{"cantidad": 2}).
		AssertOK().
		AssertJSONPath("stock", 4)
	cola.AssertPushedTimes[jobs.AvisarStockBajo](1)
}
---
$ go test ./tests/... -v -count=1 2>&1 | grep -E "^(--- |ok|FAIL|PASS)"
--- PASS: TestTheAPIReportsLaravelsVersion (0.15s)
--- PASS: TestLeerEsPublico (0.01s)
--- PASS: TestCrearPideToken (0.01s)
--- PASS: TestCrearValidaEnEspanol (0.01s)
--- PASS: TestCrearGuardaElSKUEnMayusculas (0.01s)
--- PASS: TestVenderConStockBajoEncolaUnAviso (0.01s)
--- PASS: TestNoSeVendeMasDeLoQueHay (0.01s)
--- PASS: TestTheWelcomePageRenders (0.01s)
PASS
ok  	app/tests/feature	0.224s
$ psql -c "select datname from pg_database where datname like 'inventario%' order by 1"
      datname      
-------------------
 inventario
 inventario_test_1
(2 rows)
```

## parte6/02_prueba_que_falla

`bash parte6/02_prueba_que_falla/demo.sh` · código de salida `0`

```
$ grep -n "json:\"sku\"" handlers/productos/productos.go
28:	SKU    string          `json:"sku"`
$ go test ./tests/... -count=1 2>&1 | grep -vE "^\s*$|^(=== |    [a-z_]+\.go:[0-9]+: (GET|POST|INFO|DEBUG))" | head -14
?   	app/tests	[no test files]
--- FAIL: TestCrearGuardaElSKUEnMayusculas (0.01s)
    productos_test.go:42: want "sku" to be "HUB-007", but "sku" is "hub-007"
        the response is 201 Created, redirecting to http://example.com/api/productos/1
        body: {"id":1,"nombre":"Hub USB","sku":"hub-007","stock":0,"precio":"15.00","created_at":"2026-12-04T11:32:41.373603Z","updated_at":"2026-12-04T11:32:41.373603Z"}
    productos_test.go:43: no row in productos has sku=HUB-007
        its first rows are:
          created_at=2026-12-04 11:32:41.373603 +0000 UTC id=1 nombre=Hub USB precio=15.00 sku=hub-007 stock=0 updated_at=2026-12-04 11:32:41.373603 +0000 UTC
FAIL
FAIL	app/tests/feature	0.158s
FAIL
(devuelvo el transform:"uppercase")
$ go test ./tests/... -count=1
?   	app/tests	[no test files]
ok  	app/tests/feature	0.156s
```

## parte6/03_imagen

`bash parte6/03_imagen/demo.sh` · código de salida `0`

```
--- Dockerfile
COPY --from=node:24-trixie /usr/local/bin/ /usr/local/bin/
COPY --from=node:24-trixie /usr/local/lib/node_modules/ /usr/local/lib/node_modules/
WORKDIR /src
COPY package.json package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY go.mod go.sum ./
RUN go mod download
COPY . .
RUN npm run build && CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o app .

FROM debian:trixie-slim
RUN useradd --system --uid 10001 inventario
WORKDIR /srv
COPY --from=compilar /src/app ./app
COPY --from=compilar /src/public ./public
COPY --from=compilar --chown=inventario /src/storage ./storage
USER inventario
ENV APP_ENV=production APP_DEBUG=false SERVER_HOST=0.0.0.0 SERVER_PORT=8000 LOG_CHANNEL=stderr
EXPOSE 8000
---
--- .dockerignore
.env
.git
node_modules
public/build
app
---
$ CGO_ENABLED=0 go build -trimpath -ldflags="-s -w" -o /tmp/app-estatico . && ls -l /tmp/app-estatico | awk "{print \$5, \"bytes\"}"
36802720 bytes
$ docker build -t gl-clg-inventario:1 . 2>&1 | grep -E "naming to|ERROR"
#24 naming to docker.io/library/gl-clg-inventario:1 done
$ docker image ls gl-clg-inventario:1 --format "{{.Repository}}:{{.Tag}}  {{.Size}}"
gl-clg-inventario:1  168MB
$ docker run --rm gl-clg-inventario:1 ls -l app public storage | grep -vE "^total"
-rwxr-xr-x 1 root       root       36802720 Dec  4 11:33 app

public:
drwxr-xr-x 3 root root  4096 Dec  4 11:32 build
-rw-rw-r-- 1 root root 15086 Dec  4 00:17 favicon.ico

storage:
drwxrwxr-x 4 inventario inventario 4096 Dec  4 00:17 app
drwxrwxr-x 3 inventario inventario 4096 Dec  4 00:17 framework
drwxrwxr-x 2 inventario inventario 4096 Dec  4 00:17 logs
$ docker run --rm gl-clg-inventario:1 id
uid=10001(inventario) gid=999(inventario) groups=999(inventario)
```

## parte6/04_produccion

`bash parte6/04_produccion/demo.sh` · código de salida `0`

```
$ psql -c "create database produccion"
CREATE DATABASE
$ export APP_KEY=$(./app key:generate --show)
$ export DATABASE_URL=postgres://postgres:postgres@gl-clg-pg/produccion
$ docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app migrate
The application is in production.
Command cancelled.
$ docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app migrate --force
Migrating `0001_01_01_000000_create_users_table`...
Migrating `0001_01_01_000001_create_cache_table`...
Migrating `0001_01_01_000002_create_jobs_table`...
Migrating `2026_12_04_113154_create_productos_table`...
Migrating `2026_12_04_113212_add_api_token_to_users_table`...
Migrating `2026_12_04_113217_create_avisos_table`...
Migrating `2026_12_04_113225_create_workflow_tables`...
7 migrations ran.
$ docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app db:seed productos --force
productos  1.9ms
Database seeded.
$ docker run -d --name gl-clg-app --network gl-clg -e APP_KEY -e DATABASE_URL -e APP_URL=http://gl-clg-app:8000 gl-clg-inventario:1 >/dev/null && echo arrancado
arrancado
$ curl -s -o /dev/null -w "%{http_code}\n" gl-clg-app:8000/up
200
$ curl -s gl-clg-app:8000/api/productos/resumen; echo
{"productos":5,"agotados":1,"unidades":62,"avisos":0,"valor_inventario":"1157.27"}
$ curl -s -H "Host: otro-dominio.com" gl-clg-app:8000/api/productos/resumen | grep -o "<title>[^<]*</title>"
<title>400 Bad Request</title>
$ curl -s gl-clg-app:8000/api/productos/999; echo
{"message":"Not Found"}
$ docker exec gl-clg-app ./app migrate:status | tail -4
2026_12_04_113154_create_productos_table        1      ran
2026_12_04_113212_add_api_token_to_users_table  1      ran
2026_12_04_113217_create_avisos_table           1      ran
2026_12_04_113225_create_workflow_tables        1      ran
$ docker run --rm --network gl-clg -e APP_KEY -e DATABASE_URL gl-clg-inventario:1 ./app queue:work --stop-when-empty
Processing jobs from `database:default`. Press Ctrl+C to stop.
$ docker stats --no-stream --format "{{.Name}}  {{.MemUsage}}" gl-clg-app
gl-clg-app  8.754MiB / 15.36GiB
$ docker rm -f gl-clg-app
gl-clg-app
```
