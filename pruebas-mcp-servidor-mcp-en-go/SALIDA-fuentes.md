# Fuentes (generado por fuentes.sh el 2026-12-11T20:05:16Z)

## modelcontextprotocol/go-sdk
```
$ gh api repos/modelcontextprotocol/go-sdk --jq '...'
estrellas=5467 licencia=NOASSERTION archivado=false
$ gh api repos/modelcontextprotocol/go-sdk/releases?per_page=4 --jq '.[] | ...'
v1.9.1  2026-12-07T17:04:34Z  prerelease=false
v1.9.0  2026-11-30T13:31:37Z  prerelease=false
v1.9.0-pre.1  2026-11-17T10:02:09Z  prerelease=true
v1.8.0  2026-09-14T08:05:46Z  prerelease=false
```

## mark3labs/mcp-go
```
$ gh api repos/mark3labs/mcp-go --jq '...'
estrellas=9288 licencia=MIT archivado=false
$ gh api repos/mark3labs/mcp-go/releases?per_page=4 --jq '.[] | ...'
v1.9.0  2026-12-11T13:30:53Z  prerelease=false
v1.8.0  2026-12-07T13:54:59Z  prerelease=false
v1.7.0  2026-11-30T12:48:58Z  prerelease=false
v1.6.0  2026-11-19T14:48:30Z  prerelease=false
```

## modelcontextprotocol/inspector
```
$ gh api repos/modelcontextprotocol/inspector --jq '...'
estrellas=11470 licencia=NOASSERTION archivado=false
$ gh api repos/modelcontextprotocol/inspector/releases?per_page=4 --jq '.[] | ...'
2.19.0  2026-12-11T09:46:51Z  prerelease=false
1.0.9  2026-12-11T10:33:45Z  prerelease=false
2.18.0  2026-12-05T03:12:16Z  prerelease=false
1.0.8  2026-12-04T23:08:24Z  prerelease=false
```

## modelcontextprotocol/modelcontextprotocol
```
$ gh api repos/modelcontextprotocol/modelcontextprotocol --jq '...'
estrellas=9891 licencia=NOASSERTION archivado=false
$ gh api repos/modelcontextprotocol/modelcontextprotocol/releases?per_page=4 --jq '.[] | ...'
2026-07-28  2026-07-28T16:47:49Z  prerelease=false
2026-07-28-RC  2026-05-29T12:51:22Z  prerelease=true
2025-11-25  2025-11-25T21:17:42Z  prerelease=false
2025-11-25-RC  2025-11-15T06:06:55Z  prerelease=true
```

## ollama/ollama
```
$ gh api repos/ollama/ollama --jq '...'
estrellas=189953 licencia=MIT archivado=false
$ gh api repos/ollama/ollama/releases?per_page=4 --jq '.[] | ...'
v0.40.22  2026-12-05T16:41:42Z  prerelease=false
v0.40.21  2026-12-04T03:20:31Z  prerelease=false
v0.40.20  2026-11-28T23:06:39Z  prerelease=false
v0.40.19  2026-11-26T17:52:02Z  prerelease=false
```

## go-sdk: tabla de compatibilidad (README de v1.9.1)
```
## Version Compatibility

The following table shows which versions of the Go SDK support which versions of the MCP specification:

| SDK Version     | Latest MCP Spec   | All Supported MCP Specs                                          |
|-----------------|-------------------|------------------------------------------------------------------|
| v1.7.0+         | 2026-07-28       | 2026-07-28, 2025-11-25\*, 2025-06-18, 2025-03-26, 2024-11-05    |
| v1.4.0 - v1.6.1 | 2025-11-25\*      | 2025-11-25\*, 2025-06-18, 2025-03-26, 2024-11-05                 |
| v1.2.0 - v1.3.1 | 2025-11-25\*\*    | 2025-11-25\*\*, 2025-06-18, 2025-03-26, 2024-11-05               |
| v1.0.0 - v1.1.0 | 2025-06-18        | 2025-06-18, 2025-03-26, 2024-11-05                               |

\* Client side OAuth has experimental support.

\*\* Partial support for 2025-11-25 (client side OAuth and Sampling with tools not available).

The roots, sampling, and logging features are deprecated as of protocol version
2026-07-28 by
[SEP-2577](https://modelcontextprotocol.io/seps/2577-deprecate-roots-sampling-and-logging).
The SDK continues to support them for compatibility during the deprecation
window (at least twelve months). See the individual feature documentation for
```

## go-sdk: la versión 2026-07-28 por HTTP exige modo sin estado (docs/protocol.md de v1.9.1)
```
357:> **Required for `2026-07-28`**: the streamable HTTP transport accepts
358-> requests at protocol version `2026-07-28` **only** when `Stateless = true`.
359-> Requests at that version against a non-stateless handler are rejected.
360-
42:- A **stateless** model introduced in `2026-07-28` by
43-  [SEP-2575](https://github.com/modelcontextprotocol/modelcontextprotocol/pull/2575),
44-  in which there is no `initialize`/`notifications/initialized` handshake, and
45-  each request carries its protocol version and client capabilities in
46-  `_meta`. Clients SHOULD also include their identity (`clientInfo`) on every
47-  request, and servers SHOULD include their identity (`serverInfo`) on every
48-  response.
```

## mcp-go: versión de la especificación que declara su README (v1.9.0)
```
219:mcp-go implements the Model Context Protocol specification version 2025-11-25, with backward compatibility for versions 2025-06-18, 2025-03-26, and 2024-11-05.
```

## Go
```
"version": "go1.26.12"
"version": "go1.27.5"
```

## Inspector: el v1 deja de recibir arreglos el 2027-01-01 (notas de 1.0.9)
```
1.0.9 is a security release for the deprecated v1 line. **v1 reaches end of life on 2027-01-01**, after which it gets no fixes of any kind, including security. Upgrade with `npx @modelcontextprotocol/inspector@v1-latest`, or move to v2 (`@latest`).
```
