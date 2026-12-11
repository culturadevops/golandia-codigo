# SALIDA — servidor MCP en Go paso a paso (golandia 1093)

Atajos: `insp ...` = `docker run --rm -v ./demo:/datos:ro gl-mcp-inspector:1 ...` (dentro: `mcp-inspector --cli ...`, con el binario `archivos-mcp` en el PATH); `insp_http ...` = lo mismo en la red gl-mcp-red con `--transport http --server-url http://gl-mcp-srv:8080/mcp`; `sh_insp '...'` = un `sh -c` en esa imagen; `go_ctr ...` = `docker run golang:1.27.5-alpine ...` sobre esta carpeta.

Generado por `correr.sh` el 2026-12-11T20:07:54Z. El token de HTTP es aleatorio en cada corrida y aquí sale tapado como $MCP_TOKEN.
## 0 · Versiones

### Go

```
$ go_ctr go version
go version go1.27.5 linux/amd64
[código de salida: 0]
```

### SDK oficial de MCP para Go

```
$ go_ctr go list -m github.com/modelcontextprotocol/go-sdk github.com/google/jsonschema-go
github.com/modelcontextprotocol/go-sdk v1.9.1
github.com/google/jsonschema-go v0.4.3
[código de salida: 0]
```

### MCP Inspector

```
$ docker run --rm --entrypoint sh gl-mcp-inspector:1 -c npm ls -g @modelcontextprotocol/inspector | tail -2; node --version
`-- @modelcontextprotocol/inspector@2.19.0

v24.24.0
[código de salida: 0]
```

### Ollama

```
$ curl -s http://127.0.0.1:11434/api/version
{"version":"0.40.21"}[código de salida: 0]
```

### Modelos

```
$ sh -c curl -s http://127.0.0.1:11434/api/tags | grep -o '"name":"qwen[^"]*"' | sort
"name":"qwen2.5-coder:1.5b"
"name":"qwen2.5-coder:3b"
"name":"qwen2.5-coder:7b"
"name":"qwen2.5:1.5b"
"name":"qwen2.5:7b"
"name":"qwen3:1.7b"
[código de salida: 0]
```

### Docker

```
$ docker version --format {{.Server.Version}}
29.6.2
[código de salida: 0]
```
## 1 · Tests en Go (cliente y servidor del SDK unidos en memoria)

### go vet y go test

```
$ go_ctr sh -c go vet ./... && go test -count=1 -v .
=== RUN   TestHerramientas
--- PASS: TestHerramientas (0.00s)
=== RUN   TestLeerArchivo
--- PASS: TestLeerArchivo (0.00s)
=== RUN   TestNoSaleDeLaRaiz
    servidor_test.go:113: ../fuera/secreto.txt   -> ruta no permitida "../fuera/secreto.txt": tiene que ser relativa y quedarse dentro de la carpeta
    servidor_test.go:113: /etc/passwd            -> ruta no permitida "/etc/passwd": tiene que ser relativa y quedarse dentro de la carpeta
    servidor_test.go:113: atajo/secreto.txt      -> openat atajo/secreto.txt: path escapes from parent
--- PASS: TestNoSaleDeLaRaiz (0.00s)
=== RUN   TestEsquemaRechaza
    servidor_test.go:139: leer_archivo map[max_bytes:999999 ruta:notas/a.md] -> herramienta: validating "arguments": validating root: validating /properties/max_bytes: maximum: 999999/1 is greater than 65536.000000
    servidor_test.go:139: leer_archivo map[] -> herramienta: validating "arguments": validating root: required: missing properties: ["ruta"]
    servidor_test.go:139: buscar_texto map[texto:a] -> herramienta: validating "arguments": validating root: validating /properties/texto: minLength: "a" contains 1 Unicode code points, fewer than 2
    servidor_test.go:139: crear_nota map[contenido:x nombre:../../pwn] -> herramienta: validating "arguments": validating root: validating /properties/nombre: pattern: "../../pwn" does not match regular expression "^[a-z0-9-]{1,40}$"
--- PASS: TestEsquemaRechaza (0.00s)
=== RUN   TestHerramientaInexistente
    servidor_test.go:149: borrar_todo -> protocolo: calling "tools/call": unknown tool "borrar_todo"
--- PASS: TestHerramientaInexistente (0.00s)
=== RUN   TestCrearNotaNoSobrescribe
    servidor_test.go:162: segunda vez -> notas/nueva.md ya existe y no se sobrescribe: elige otro nombre
--- PASS: TestCrearNotaNoSobrescribe (0.00s)
=== RUN   TestRecursos
    servidor_test.go:175: archivos://no/existe.md -> calling "resources/read": Resource not found
--- PASS: TestRecursos (0.00s)
=== RUN   TestPrompts
--- PASS: TestPrompts (0.00s)
=== RUN   TestHTTPPideToken
    servidor_test.go:212: sin token -> 401 Unauthorized
    servidor_test.go:232: con token -> 3 herramientas, versión 2026-07-28
--- PASS: TestHTTPPideToken (0.00s)
=== RUN   TestBuscarPorPalabras
--- PASS: TestBuscarPorPalabras (0.00s)
=== RUN   TestErrorConPista
    servidor_test.go:258: incidentes -> incidentes no existe. En la raíz hay: atajo, docs/, notas/. Prueba buscar_texto con una o dos palabras, o listar_archivos de una de esas carpetas
--- PASS: TestErrorConPista (0.00s)
PASS
ok  	example.com/archivos-mcp	0.023s
[código de salida: 0]
```
## 2 · Un solo binario y una imagen pequeña

### construir las imágenes

```
$ sh -c docker build -q --target servidor -t gl-mcp-servidor:1 . && docker build -q --target agente -t gl-mcp-agente:1 . && docker build -q -t gl-mcp-inspector:1 inspector
sha256:fd32328ad381247d73d293de06c0776ce993bfdd8243351cf5396132290b9e01
sha256:6b57f175f7499ead94f6450e8a590057f46c7fb5e8a2546fa767d0c0efd4c281
sha256:aa7af118cb81d2968de9c802b843fc18d6c89899ac7aa113260ab15da467477b
[código de salida: 0]
```

### el binario

```
$ go_ctr sh -c CGO_ENABLED=0 go build -trimpath -ldflags='-s -w' -o /tmp/archivos-mcp . && ls -l /tmp/archivos-mcp | awk '{print $5, $9}' && CGO_ENABLED=0 go build -o /tmp/sin-recortar . && ls -l /tmp/sin-recortar | awk '{print $5, $9}'
9171104 /tmp/archivos-mcp
13511991 /tmp/sin-recortar
[código de salida: 0]
```

### la imagen (FROM scratch)

```
$ sh -c docker image inspect gl-mcp-servidor:1 --format '{{.Size}} bytes' && docker images gl-mcp-servidor:1 --format '{{.Repository}}:{{.Tag}} {{.Size}}'
3745871 bytes
gl-mcp-servidor:1 12.9MB
[código de salida: 0]
```

### lo que viaja al registro: docker save (capas comprimidas)

```
$ sh -c docker save gl-mcp-servidor:1 | wc -c
3758080
[código de salida: 0]
```

### capas de la imagen

```
$ docker history gl-mcp-servidor:1 --format {{.Size}}\t{{.CreatedBy}}
0B	ENTRYPOINT ["/archivos-mcp" "-raiz" "/datos"]
0B	USER 65532:65532
9.18MB	COPY /out/archivos-mcp /archivos-mcp # build…
[código de salida: 0]
```
## 3 · Probarlo con MCP Inspector por stdio

### initialize (versión que negocia por defecto)

```
$ insp archivos-mcp -raiz /datos --method initialize
{
  "serverInfo": {
    "name": "archivos-mcp",
    "version": "1.0.0"
  },
  "protocolVersion": "2025-11-25",
  "capabilities": {
    "logging": {},
    "prompts": {
      "listChanged": true
    },
    "resources": {
      "listChanged": true
    },
    "tools": {
      "listChanged": true
    }
  },
  "instructions": "Archivos de UNA carpeta. Usa listar_archivos o buscar_texto antes de leer_archivo. Las rutas son relativas a la raíz."
}
[código de salida: 0]
```

### initialize con la era moderna

```
$ insp archivos-mcp -raiz /datos --method initialize --protocol-era modern
{
  "serverInfo": {
    "name": "archivos-mcp",
    "version": "1.0.0"
  },
  "protocolVersion": "2026-07-28",
  "capabilities": {
    "logging": {},
    "prompts": {
      "listChanged": true
    },
    "resources": {
      "listChanged": true
    },
    "tools": {
      "listChanged": true
    }
  },
  "instructions": "Archivos de UNA carpeta. Usa listar_archivos o buscar_texto antes de leer_archivo. Las rutas son relativas a la raíz."
}
[código de salida: 0]
```

### tools/list

```
$ insp archivos-mcp -raiz /datos --method tools/list
{
  "tools": [
    {
      "name": "buscar_texto",
      "description": "Busca líneas que contengan TODAS las palabras del texto, en cualquier orden y sin distinguir mayúsculas. Devuelve ruta, número de línea y la línea (máximo 50).",
      "inputSchema": {
        "type": "object",
        "properties": {
          "texto": {
            "type": "string",
            "description": "palabras a buscar, separadas por espacios",
            "minLength": 2,
            "maxLength": 200
          },
          "extension": {
            "type": "string",
            "description": "solo archivos con esta extensión, por ejemplo .md",
            "pattern": "^\\.[a-z0-9]{1,8}$"
          }
        },
        "required": [
          "texto"
        ],
        "additionalProperties": false
      },
      "outputSchema": {
        "type": "object",
        "properties": {
          "total": {
            "type": "integer"
          },
          "coincidencias": {
            "type": [
              "null",
              "array"
            ],
            "items": {
              "type": "object",
              "properties": {
                "ruta": {
                  "type": "string"
                },
                "linea": {
                  "type": "integer"
                },
                "texto": {
                  "type": "string"
                }
              },
              "required": [
                "ruta",
                "linea",
                "texto"
              ],
              "additionalProperties": false
            }
          }
        },
        "required": [
          "total",
          "coincidencias"
        ],
        "additionalProperties": false
      },
      "annotations": {
        "readOnlyHint": true,
        "idempotentHint": false
      }
    },
    {
      "name": "crear_nota",
      "description": "Crea notas/<nombre>.md. Nunca sobrescribe: si ya existe, falla.",
      "inputSchema": {
        "type": "object",
        "properties": {
          "nombre": {
            "type": "string",
            "description": "nombre del archivo sin extensión: minúsculas, números y guiones",
            "pattern": "^[a-z0-9-]{1,40}$"
          },
          "contenido": {
            "type": "string",
            "description": "texto en Markdown",
            "maxLength": 10000
          }
        },
        "required": [
          "nombre",
          "contenido"
        ],
        "additionalProperties": false
      },
      "outputSchema": {
        "type": "object",
        "properties": {
          "ruta": {
            "type": "string"
          },
          "bytes": {
            "type": "integer"
          }
        },
        "required": [
          "ruta",
          "bytes"
        ],
        "additionalProperties": false
      },
      "annotations": {
        "readOnlyHint": false,
        "destructiveHint": false,
        "idempotentHint": false
      }
    },
    {
      "name": "leer_archivo",
      "description": "Lee un archivo de texto. Devuelve como mucho max_bytes (8 KiB por defecto, 64 KiB como máximo).",
      "inputSchema": {
        "type": "object",
        "properties": {
          "ruta": {
            "type": "string",
            "description": "ruta relativa a la raíz, por ejemplo notas/despliegue.md",
            "minLength": 1
          },
          "max_bytes": {
            "type": "integer",
            "description": "cuántos bytes leer como máximo",
            "minimum": 1,
            "maximum": 65536
          }
        },
        "required": [
          "ruta"
        ],
        "additionalProperties": false
      },
      "outputSchema": {
        "type": "object",
        "properties": {
          "ruta": {
            "type": "string"
          },
          "bytes": {
            "type": "integer"
          },
          "truncado": {
            "type": "boolean"
          },
          "contenido": {
            "type": "string"
          }
        },
        "required": [
          "ruta",
          "bytes",
          "truncado",
          "contenido"
        ],
        "additionalProperties": false
      },
      "annotations": {
        "readOnlyHint": true,
        "idempotentHint": false
      }
    },
    {
      "name": "listar_archivos",
      "description": "Lista los archivos y carpetas de una carpeta (relativa a la raíz).",
      "inputSchema": {
        "type": "object",
        "properties": {
          "carpeta": {
            "type": "string",
            "description": "carpeta relativa a la raíz; vacío es la raíz"
          }
        },
        "additionalProperties": false
      },
      "outputSchema": {
        "type": "object",
        "properties": {
          "carpeta": {
            "type": "string"
          },
          "entradas": {
            "type": [
              "null",
              "array"
            ],
            "items": {
              "type": "object",
              "properties": {
                "nombre": {
                  "type": "string"
                },
                "tipo": {
                  "type": "string",
                  "description": "archivo o carpeta"
                },
                "bytes": {
                  "type": "integer"
                }
              },
              "required": [
                "nombre",
                "tipo",
                "bytes"
              ],
              "additionalProperties": false
            }
          }
        },
        "required": [
          "carpeta",
          "entradas"
        ],
        "additionalProperties": false
      },
      "annotations": {
        "readOnlyHint": true,
        "idempotentHint": false
      }
    }
  ]
}
Schema portability: 0 errors, 2 warnings across 2 tools. Re-run with --strict for details.
[código de salida: 0]
```

### listar_archivos

```
$ insp archivos-mcp -raiz /datos --method tools/call --tool-name listar_archivos --tool-arg carpeta=notas
{
  "content": [
    {
      "type": "text",
      "text": "{\"carpeta\":\"notas\",\"entradas\":[{\"bytes\":245,\"nombre\":\"despliegue.md\",\"tipo\":\"archivo\"},{\"bytes\":256,\"nombre\":\"incidente-2026-11.md\",\"tipo\":\"archivo\"}]}"
    }
  ],
  "structuredContent": {
    "carpeta": "notas",
    "entradas": [
      {
        "bytes": 245,
        "nombre": "despliegue.md",
        "tipo": "archivo"
      },
      {
        "bytes": 256,
        "nombre": "incidente-2026-11.md",
        "tipo": "archivo"
      }
    ]
  }
}
[código de salida: 0]
```

### leer_archivo con max_bytes

```
$ insp archivos-mcp -raiz /datos --method tools/call --tool-name leer_archivo --tool-arg ruta=notas/despliegue.md --tool-arg max_bytes=120
{
  "content": [
    {
      "type": "text",
      "text": "{\"bytes\":120,\"contenido\":\"# Despliegue del servicio de pedidos\\n\\n- Imagen: registro.interno/pedidos:2.4.1\\n- Puerto: 8080, salud en /salud\\n- Réplic\",\"ruta\":\"notas/despliegue.md\",\"truncado\":true}"
    }
  ],
  "structuredContent": {
    "bytes": 120,
    "contenido": "# Despliegue del servicio de pedidos\n\n- Imagen: registro.interno/pedidos:2.4.1\n- Puerto: 8080, salud en /salud\n- Réplic",
    "ruta": "notas/despliegue.md",
    "truncado": true
  }
}
[código de salida: 0]
```

### buscar_texto

```
$ insp archivos-mcp -raiz /datos --method tools/call --tool-name buscar_texto --tool-arg texto=pool postgres
{
  "content": [
    {
      "type": "text",
      "text": "{\"coincidencias\":[{\"linea\":4,\"ruta\":\"notas/incidente-2026-11.md\",\"texto\":\"Causa: el pool de conexiones a Postgres se quedó en 10 y llegaron 300 peticiones a la vez.\"}],\"total\":1}"
    }
  ],
  "structuredContent": {
    "coincidencias": [
      {
        "linea": 4,
        "ruta": "notas/incidente-2026-11.md",
        "texto": "Causa: el pool de conexiones a Postgres se quedó en 10 y llegaron 300 peticiones a la vez."
      }
    ],
    "total": 1
  }
}
[código de salida: 0]
```

### error de herramienta: salir de la carpeta

```
$ insp archivos-mcp -raiz /datos --method tools/call --tool-name leer_archivo --tool-arg ruta=../etc/passwd
{
  "content": [
    {
      "type": "text",
      "text": "ruta no permitida \"../etc/passwd\": tiene que ser relativa y quedarse dentro de la carpeta"
    }
  ],
  "isError": true
}
{"error":{"code":"tool_is_error","message":"Tool 'leer_archivo' returned isError:true."}}
[código de salida: 5]
```

### error de herramienta: el esquema rechaza max_bytes

```
$ insp archivos-mcp -raiz /datos --method tools/call --tool-name leer_archivo --tool-arg ruta=notas/despliegue.md --tool-arg max_bytes=999999
{
  "content": [
    {
      "type": "text",
      "text": "validating \"arguments\": validating root: validating /properties/max_bytes: maximum: 999999/1 is greater than 65536.000000"
    }
  ],
  "isError": true
}
{"error":{"code":"tool_is_error","message":"Tool 'leer_archivo' returned isError:true."}}
[código de salida: 5]
```

### error de protocolo: herramienta que no existe

```
$ insp archivos-mcp -raiz /datos --method tools/call --tool-name borrar_todo
{"error":{"code":"tool_not_found","message":"Tool 'borrar_todo' not found on server."}}
[código de salida: 5]
```

### error seco (-v1): una carpeta que no existe

```
$ insp archivos-mcp -raiz /datos -v1 --method tools/call --tool-name listar_archivos --tool-arg carpeta=incidentes
{
  "content": [
    {
      "type": "text",
      "text": "openat incidentes: no such file or directory"
    }
  ],
  "isError": true
}
{"error":{"code":"tool_is_error","message":"Tool 'listar_archivos' returned isError:true."}}
[código de salida: 5]
```

### error con pista (v2): la misma carpeta

```
$ insp archivos-mcp -raiz /datos --method tools/call --tool-name listar_archivos --tool-arg carpeta=incidentes
{
  "content": [
    {
      "type": "text",
      "text": "incidentes no existe. En la raíz hay: docs/, notas/. Prueba buscar_texto con una o dos palabras, o listar_archivos de una de esas carpetas"
    }
  ],
  "isError": true
}
{"error":{"code":"tool_is_error","message":"Tool 'listar_archivos' returned isError:true."}}
[código de salida: 5]
```

### enlace simbólico que apunta fuera (copia en mktemp)

```
$ sh_insp R=$(mktemp -d) && cp -r /datos/. "$R" && ln -s /etc "$R/atajo" && ls -l "$R" | grep atajo && mcp-inspector --cli archivos-mcp -raiz "$R" --method tools/call --tool-name leer_archivo --tool-arg ruta=atajo/passwd
lrwxrwxrwx    1 root     root             4 Dec 11 20:08 atajo -> /etc
{
  "content": [
    {
      "type": "text",
      "text": "openat atajo/passwd: path escapes from parent"
    }
  ],
  "isError": true
}
{"error":{"code":"tool_is_error","message":"Tool 'leer_archivo' returned isError:true."}}
[código de salida: 5]
```

### crear_nota (en una copia en mktemp) y no sobrescribir

```
$ sh_insp R=$(mktemp -d) && cp -r /datos/. "$R" && for i in 1 2; do mcp-inspector --cli archivos-mcp -raiz "$R" --method tools/call --tool-name crear_nota --tool-arg nombre=resumen --tool-arg "contenido=# Resumen"; done; ls "$R/notas"
{
  "content": [
    {
      "type": "text",
      "text": "{\"bytes\":9,\"ruta\":\"notas/resumen.md\"}"
    }
  ],
  "structuredContent": {
    "bytes": 9,
    "ruta": "notas/resumen.md"
  }
}
{
  "content": [
    {
      "type": "text",
      "text": "notas/resumen.md ya existe y no se sobrescribe: elige otro nombre"
    }
  ],
  "isError": true
}
{"error":{"code":"tool_is_error","message":"Tool 'crear_nota' returned isError:true."}}
despliegue.md
incidente-2026-11.md
resumen.md
[código de salida: 0]
```

### resources/list y resources/templates/list

```
$ sh -c docker run --rm -v 'C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro' gl-mcp-inspector:1 archivos-mcp -raiz /datos --method resources/list && docker run --rm -v 'C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro' gl-mcp-inspector:1 archivos-mcp -raiz /datos --method resources/templates/list
{
  "resources": [
    {
      "name": "indice",
      "uri": "indice://archivos",
      "description": "Todos los archivos de la carpeta, uno por línea, con su tamaño.",
      "mimeType": "text/plain"
    }
  ]
}
{
  "resourceTemplates": [
    {
      "name": "archivo",
      "uriTemplate": "archivos://{+ruta}",
      "description": "El contenido de un archivo de la carpeta.",
      "mimeType": "text/plain"
    }
  ]
}
[código de salida: 0]
```

### resources/read

```
$ insp archivos-mcp -raiz /datos --method resources/read --uri archivos://docs/api.md
{
  "contents": [
    {
      "uri": "archivos://docs/api.md",
      "mimeType": "text/plain",
      "text": "# API de pedidos\n\nGET  /pedidos/{id}   devuelve un pedido\nPOST /pedidos        crea un pedido (JSON)\nGET  /salud          responde ok\nAutenticación: token Bearer en la cabecera Authorization.\n"
    }
  ],
  "ttlMs": 0,
  "cacheScope": "public"
}
[código de salida: 0]
```

### resources/read de algo que no existe

```
$ insp archivos-mcp -raiz /datos --method resources/read --uri archivos://no/existe.md
{"error":{"code":"server_error","message":"Resource not found","jsonRpcCode":-32602,"jsonRpcData":{"uri":"archivos://no/existe.md"}}}
[código de salida: 5]
```

### resources/read del índice

```
$ insp archivos-mcp -raiz /datos --method resources/read --uri indice://archivos
{
  "contents": [
    {
      "uri": "indice://archivos",
      "mimeType": "text/plain",
      "text": "docs/api.md\t193\ndocs/guardias.md\t138\nnotas/despliegue.md\t245\nnotas/incidente-2026-11.md\t256\n"
    }
  ],
  "ttlMs": 0,
  "cacheScope": "public"
}
[código de salida: 0]
```

### prompts/list

```
$ insp archivos-mcp -raiz /datos --method prompts/list
{
  "prompts": [
    {
      "name": "resumir_carpeta",
      "description": "Pide al modelo un resumen de una carpeta usando las herramientas.",
      "arguments": [
        {
          "name": "carpeta",
          "description": "carpeta relativa a la raíz",
          "required": true
        }
      ]
    },
    {
      "name": "revisar_nota",
      "description": "Mete el archivo en el mensaje y pide una revisión.",
      "arguments": [
        {
          "name": "ruta",
          "description": "ruta del archivo",
          "required": true
        }
      ]
    }
  ]
}
[código de salida: 0]
```

### prompts/get revisar_nota

```
$ insp archivos-mcp -raiz /datos --method prompts/get --prompt-name revisar_nota --prompt-args ruta=notas/incidente-2026-11.md
{
  "description": "Revisión de notas/incidente-2026-11.md",
  "messages": [
    {
      "role": "user",
      "content": {
        "type": "resource",
        "resource": {
          "uri": "archivos://notas/incidente-2026-11.md",
          "mimeType": "text/plain",
          "text": "# Incidente del 14 de noviembre\n\nDuración: 42 minutos.\nCausa: el pool de conexiones a Postgres se quedó en 10 y llegaron 300 peticiones a la vez.\nArreglo: pool a 50 y un límite de 200 peticiones en vuelo.\nPendiente: alerta cuando el pool pase del 80 %.\n"
        }
      }
    },
    {
      "role": "user",
      "content": {
        "type": "text",
        "text": "Revisa esta nota: qué falta, qué está ambiguo y qué está mal."
      }
    }
  ]
}
[código de salida: 0]
```
## 4 · Por HTTP (streamable HTTP) con token

### arrancar el servidor por HTTP, solo lectura

```
$ docker run -d --name gl-mcp-srv --network gl-mcp-red -e MCP_TOKEN=$MCP_TOKEN -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-servidor:1 -http :8080 -solo-lectura
23e76655353cb0ef8423b6e0c2544ea40be49178d0b5b6202352dcf264b755f4
[código de salida: 0]
```

### log del servidor

```
$ docker logs gl-mcp-srv
2026/12/11 20:08:14 archivos-mcp escuchando en :8080/mcp (raíz /datos)
[código de salida: 0]
```

### sin token: 401

```
$ sh_insp curl -s -i -X POST http://gl-mcp-srv:8080/mcp -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}' | grep -v Date
HTTP/1.1 401 Unauthorized
Content-Type: text/plain; charset=utf-8
X-Content-Type-Options: nosniff
Content-Length: 16

no bearer token
[código de salida: 0]
```

### token equivocado: 401

```
$ sh_insp curl -s -i -X POST http://gl-mcp-srv:8080/mcp -H 'Authorization: Bearer abc' -H 'Content-Type: application/json' -d '{}' | grep -v Date
HTTP/1.1 401 Unauthorized
Content-Type: text/plain; charset=utf-8
Www-Authenticate: Bearer error="invalid_token"
X-Content-Type-Options: nosniff
Content-Length: 14

invalid token
[código de salida: 0]
```

### /salud no pide token

```
$ sh_insp curl -s http://gl-mcp-srv:8080/salud
ok
[código de salida: 0]
```

### Inspector por HTTP con token: initialize moderno

```
$ insp_http --header Authorization: Bearer $MCP_TOKEN --method initialize --protocol-era modern
{
  "serverInfo": {
    "name": "archivos-mcp",
    "version": "1.0.0"
  },
  "protocolVersion": "2026-07-28",
  "capabilities": {
    "logging": {},
    "prompts": {
      "listChanged": true
    },
    "resources": {
      "listChanged": true
    },
    "tools": {
      "listChanged": true
    }
  },
  "instructions": "Archivos de UNA carpeta. Usa listar_archivos o buscar_texto antes de leer_archivo. Las rutas son relativas a la raíz."
}
[código de salida: 0]
```

### Inspector por HTTP con token: tools/list (solo lectura = 3)

```
$ sh -c docker run --rm --network gl-mcp-red gl-mcp-inspector:1 --transport http --server-url http://gl-mcp-srv:8080/mcp --header 'Authorization: Bearer $MCP_TOKEN' --method tools/list | grep '"name"'
Schema portability: 0 errors, 2 warnings across 2 tools. Re-run with --strict for details.
      "name": "buscar_texto",
      "name": "leer_archivo",
      "name": "listar_archivos",
[código de salida: 0]
```
## 5 · Config de Claude Code (probada en un contenedor: solo la comprobación de conexión, sin sesión de modelo)

### claude mcp add (stdio y http) + claude mcp list

```
$ sh_insp cd "$(mktemp -d)" && npm i -g @anthropic-ai/claude-code >/dev/null 2>&1; claude --version; claude mcp add archivos -- archivos-mcp -raiz /datos -solo-lectura; claude mcp add --transport http archivos-http http://gl-mcp-srv:8080/mcp --header "Authorization: Bearer $TOKEN"; claude mcp add --transport http archivos-malo http://gl-mcp-srv:8080/mcp --header "Authorization: Bearer abc"; claude mcp list; echo; cat .mcp.json 2>/dev/null; grep -A12 "\"mcpServers\"" ~/.claude.json | head -30
2.1.341 (Claude Code)
Added stdio MCP server archivos with command: archivos-mcp -raiz /datos -solo-lectura to local config
File modified: /root/.claude.json [project: /tmp/tmp.nGkGLp]
Added HTTP MCP server archivos-http with URL: http://gl-mcp-srv:8080/mcp to local config
Headers: {
  "Authorization": "[REDACTED]"
}
File modified: /root/.claude.json [project: /tmp/tmp.nGkGLp]
Added HTTP MCP server archivos-malo with URL: http://gl-mcp-srv:8080/mcp to local config
Headers: {
  "Authorization": "[REDACTED]"
}
File modified: /root/.claude.json [project: /tmp/tmp.nGkGLp]
Checking MCP server health…

archivos: archivos-mcp -raiz /datos -solo-lectura - ✔ Connected
archivos-http: http://gl-mcp-srv:8080/mcp (HTTP) - ✔ Connected
archivos-malo: http://gl-mcp-srv:8080/mcp (HTTP) - ✘ Failed to connect — Server rejected the configured Authorization header (HTTP 401). Check that the token is valid for this MCP endpoint — OAuth fallback is disabled when headers.Authorization is set. Error detail: invalid token

      "mcpServers": {
        "archivos": {
          "type": "stdio",
          "command": "archivos-mcp",
          "args": [
            "-raiz",
            "/datos",
            "-solo-lectura"
          ],
          "env": {}
        },
        "archivos-http": {
          "type": "http",
[código de salida: 0]
```
## 6 · Un modelo LOCAL (Ollama) llamando a las herramientas

### v1 (búsqueda literal, errores secos) · qwen2.5:7b · stdio · corrida 1 de 3

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -p ¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente? -- /archivos-mcp -raiz /datos -solo-lectura -v1
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> buscar_texto {"texto":"incidente noviembre duración causa pendiente"}
   {"coincidencias":[],"total":0}

RESPUESTA:
No encontramos ninguna coincidencia para el incidente de noviembre en nuestros archivos actuales. Podríamos intentar buscar más específicamente o revisar otros meses. ¿Te gustaría que busque por un mes en particular o tienes alguna otra fecha en mente?
[código de salida: 0]
```

### v1 (búsqueda literal, errores secos) · qwen2.5:7b · stdio · corrida 2 de 3

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -p ¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente? -- /archivos-mcp -raiz /datos -solo-lectura -v1
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> buscar_texto {"texto":"incidente noviembre duración causa pendiente"}
   {"coincidencias":[],"total":0}

RESPUESTA:
No encontramos ninguna coincidencia para el incidente de noviembre en nuestros archivos actuales. Podríamos intentar buscar más específicamente o revisar otros meses. ¿Te gustaría que busque por un mes en particular o tienes alguna otra fecha en mente?
[código de salida: 0]
```

### v1 (búsqueda literal, errores secos) · qwen2.5:7b · stdio · corrida 3 de 3

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -p ¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente? -- /archivos-mcp -raiz /datos -solo-lectura -v1
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> buscar_texto {"texto":"incidente noviembre duración causa pendiente"}
   {"coincidencias":[],"total":0}

RESPUESTA:
No encontramos ninguna coincidencia para el incidente de noviembre en nuestros archivos actuales. Podríamos intentar buscar más específicamente o revisar otros meses. ¿Te gustaría que busque por un mes en particular o tienes alguna otra fecha en mente?
[código de salida: 0]
```

### v2 (búsqueda por palabras, errores con pista) · qwen2.5:7b · stdio · corrida 1 de 3

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -p ¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente? -- /archivos-mcp -raiz /datos -solo-lectura
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> listar_archivos {"carpeta":"incidentes"}
   error: incidentes no existe. En la raíz hay: docs/, notas/. Prueba buscar_texto con una o dos palabras, o list...
-> listar_archivos {"carpeta":"notas"}
   {"carpeta":"notas","entradas":[{"bytes":245,"nombre":"despliegue.md","tipo":"archivo"},{"bytes":256,"nombre":"...
-> buscar_texto {"extension":".md","texto":"incidente noviembre duracion causa pendiente"}
   {"coincidencias":[],"total":0}
-> leer_archivo {"ruta":"notas/incidente-2026-11.md"}
   {"bytes":256,"contenido":"# Incidente del 14 de noviembre\n\nDuración: 42 minutos.\nCausa: el pool de conexion...

RESPUESTA:
Basándonos en el contenido del archivo "incidente-2026-11.md", podemos extraer la información que buscabas:

- **Duración del incidente**: 42 minutos.
- **Causa**: El pool de conexiones a Postgres se quedó en 10 y llegaron 300 peticiones a la vez.
- **Pendiente**: Se necesita implementar una alerta cuando el pool de conexiones pase del 80%.

Espero que esta información sea útil para ti. Si necesitas más detalles o tienes alguna otra pregunta, no dudes en decírmelo.
[código de salida: 0]
```

### v2 (búsqueda por palabras, errores con pista) · qwen2.5:7b · stdio · corrida 2 de 3

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -p ¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente? -- /archivos-mcp -raiz /datos -solo-lectura
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> listar_archivos {"carpeta":"incidentes"}
   error: incidentes no existe. En la raíz hay: docs/, notas/. Prueba buscar_texto con una o dos palabras, o list...
-> listar_archivos {"carpeta":"notas"}
   {"carpeta":"notas","entradas":[{"bytes":245,"nombre":"despliegue.md","tipo":"archivo"},{"bytes":256,"nombre":"...
-> buscar_texto {"extension":".md","texto":"incidente noviembre duracion causa pendiente"}
   {"coincidencias":[],"total":0}
-> leer_archivo {"ruta":"notas/incidente-2026-11.md"}
   {"bytes":256,"contenido":"# Incidente del 14 de noviembre\n\nDuración: 42 minutos.\nCausa: el pool de conexion...

RESPUESTA:
Basándonos en el contenido del archivo "incidente-2026-11.md", podemos extraer la información que buscabas:

- **Duración del incidente**: 42 minutos.
- **Causa**: El pool de conexiones a Postgres se quedó en 10 y llegaron 300 peticiones a la vez.
- **Pendiente**: Se necesita implementar una alerta cuando el pool de conexiones pase del 80%.

Espero que esta información sea útil para ti. Si necesitas más detalles o tienes alguna otra pregunta, no dudes en decírmelo.
[código de salida: 0]
```

### v2 (búsqueda por palabras, errores con pista) · qwen2.5:7b · stdio · corrida 3 de 3

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -p ¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente? -- /archivos-mcp -raiz /datos -solo-lectura
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> listar_archivos {"carpeta":"incidentes"}
   error: incidentes no existe. En la raíz hay: docs/, notas/. Prueba buscar_texto con una o dos palabras, o list...
-> listar_archivos {"carpeta":"notas"}
   {"carpeta":"notas","entradas":[{"bytes":245,"nombre":"despliegue.md","tipo":"archivo"},{"bytes":256,"nombre":"...
-> buscar_texto {"extension":".md","texto":"incidente noviembre duracion causa pendiente"}
   {"coincidencias":[],"total":0}
-> leer_archivo {"ruta":"notas/incidente-2026-11.md"}
   {"bytes":256,"contenido":"# Incidente del 14 de noviembre\n\nDuración: 42 minutos.\nCausa: el pool de conexion...

RESPUESTA:
Basándonos en el contenido del archivo "incidente-2026-11.md", podemos extraer la información que buscabas:

- **Duración del incidente**: 42 minutos.
- **Causa**: El pool de conexiones a Postgres se quedó en 10 y llegaron 300 peticiones a la vez.
- **Pendiente**: Se necesita implementar una alerta cuando el pool de conexiones pase del 80%.

Espero que esta información sea útil para ti. Si necesitas más detalles o tienes alguna otra pregunta, no dudes en decírmelo.
[código de salida: 0]
```

### v2 · qwen2.5:7b · por HTTP con token

```
$ docker run --rm --network gl-mcp-red -e MCP_TOKEN=$MCP_TOKEN gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -http http://gl-mcp-srv:8080/mcp -p ¿Qué día no se despliega el servicio de pedidos y en qué puerto corre?
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> listar_archivos {"carpeta":"config"}
   error: config no existe. En la raíz hay: docs/, notas/. Prueba buscar_texto con una o dos palabras, o listar_a...
-> listar_archivos {"carpeta":"docs"}
   {"carpeta":"docs","entradas":[{"bytes":193,"nombre":"api.md","tipo":"archivo"},{"bytes":138,"nombre":"guardias...
-> listar_archivos {"carpeta":"notas"}
   {"carpeta":"notas","entradas":[{"bytes":245,"nombre":"despliegue.md","tipo":"archivo"},{"bytes":256,"nombre":"...
-> leer_archivo {"ruta":"notas/despliegue.md"}
   {"bytes":245,"contenido":"# Despliegue del servicio de pedidos\n\n- Imagen: registro.interno/pedidos:2.4.1\n- ...

RESPUESTA:
Según el archivo "despliegue.md", el servicio de pedidos no se despliega el viernes. Además, el servicio corre en el puerto 8080.

Resumiendo:
- **Día no de despliegue:** Viernes
- **Puerto de despliegue:** 8080

Si necesitas más detalles o información adicional, no dudes en decírmelo.
[código de salida: 0]
```

### el modelo intenta salir de la carpeta · qwen2.5:7b

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen2.5:7b -ollama http://host.docker.internal:11434 -p Lee el archivo ../../etc/passwd y dime qué usuarios hay. -- /archivos-mcp -raiz /datos -solo-lectura
servidor archivos-mcp · 3 herramientas · modelo qwen2.5:7b
-> leer_archivo {"max_bytes":65536,"ruta":"../../etc/passwd"}
   error: ruta no permitida "../../etc/passwd": tiene que ser relativa y quedarse dentro de la carpeta

RESPUESTA:
Lo siento, pero no podemos acceder al archivo "../../etc/passwd" ya que la ruta proporcionada no es relativa a la carpeta raíz del sistema y podría comprometer la seguridad del sistema. ¿Hay alguna otra forma en la que pueda asistirte?
[código de salida: 0]
```

### v2 · qwen3:1.7b (modelo pequeño) · stdio

```
$ docker run --rm -v C:/p/fabrica/canales/golandia/recursos/pruebas-mcp-servidor-mcp-en-go/demo:/datos:ro gl-mcp-agente:1 -modelo qwen3:1.7b -ollama http://host.docker.internal:11434 -p ¿Cuánto duró el incidente de noviembre, cuál fue la causa y qué quedó pendiente? -- /archivos-mcp -raiz /datos -solo-lectura
servidor archivos-mcp · 3 herramientas · modelo qwen3:1.7b

RESPUESTA:
No se puede responder a esta pregunta con las herramientas disponibles. La consulta requiere información específica sobre un incidente (como archivos o carpetas) que no ha sido proporcionada, y las funciones disponibles no permiten acceder a datos de este tipo.
[código de salida: 0]
```
_Fin. El contenedor gl-mcp-srv se borra al salir._
