#!/usr/bin/env bash
# fuentes.sh — versiones y datos verificables de las fuentes oficiales (GitHub API y go.dev) -> SALIDA-fuentes.md
set -u
cd "$(dirname "$0")"
O=SALIDA-fuentes.md
{
echo "# Fuentes (generado por fuentes.sh el $(date -u +%Y-%m-%dT%H:%M:%SZ))"
for r in modelcontextprotocol/go-sdk mark3labs/mcp-go modelcontextprotocol/inspector modelcontextprotocol/modelcontextprotocol ollama/ollama; do
  echo; echo "## $r"; echo '```'
  echo "\$ gh api repos/$r --jq '...'"
  gh api repos/$r --jq '"estrellas=\(.stargazers_count) licencia=\(.license.spdx_id) archivado=\(.archived)"'
  echo "\$ gh api repos/$r/releases?per_page=4 --jq '.[] | ...'"
  gh api "repos/$r/releases?per_page=4" --jq '.[] | "\(.tag_name)  \(.published_at)  prerelease=\(.prerelease)"'
  echo '```'
done
echo; echo "## go-sdk: tabla de compatibilidad (README de v1.9.1)"; echo '```'
gh api "repos/modelcontextprotocol/go-sdk/contents/README.md?ref=v1.9.1" --jq .content | base64 -d | sed -n '/## Version Compatibility/,/## Getting started/p' | head -20
echo '```'
echo; echo "## go-sdk: la versión 2026-07-28 por HTTP exige modo sin estado (docs/protocol.md de v1.9.1)"; echo '```'
gh api "repos/modelcontextprotocol/go-sdk/contents/docs/protocol.md?ref=v1.9.1" --jq .content | base64 -d | grep -n -A3 "Required for \`2026-07-28\`"
gh api "repos/modelcontextprotocol/go-sdk/contents/docs/protocol.md?ref=v1.9.1" --jq .content | base64 -d | grep -n -A6 "A \*\*stateless\*\* model introduced"
echo '```'
echo; echo "## mcp-go: versión de la especificación que declara su README (v1.9.0)"; echo '```'
gh api "repos/mark3labs/mcp-go/contents/README.md?ref=v1.9.0" --jq .content | base64 -d | grep -n "implements the Model Context Protocol specification"
echo '```'
echo; echo "## Go"; echo '```'
curl -s "https://go.dev/dl/?mode=json" | grep -o '"version": *"go[0-9.]*"' | sort -u
echo '```'
echo; echo "## Inspector: el v1 deja de recibir arreglos el 2027-01-01 (notas de 1.0.9)"; echo '```'
gh api repos/modelcontextprotocol/inspector/releases/tags/1.0.9 --jq .body | grep -i "end of life" | head -2
echo '```'
} > "$O"
echo "hecho: $O"
