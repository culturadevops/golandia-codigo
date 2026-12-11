#!/bin/bash
# fuentes.sh — madurez y comunidad con datos verificables (API de GitHub con gh, proxy de módulos de Go, crates.io). → SALIDA-fuentes.md
{
echo "# SALIDA — madurez y comunidad (golandia 1087), $(date -u '+%Y-%m-%d %H:%M') UTC"
echo; echo '```'
for r in laravel/go laravel/go-framework laravel/rust laravel/rust-framework; do
  echo "\$ gh api repos/$r"
  gh api repos/$r --jq '"estrellas=\(.stargazers_count) forks=\(.forks_count) issues+PR abiertos=\(.open_issues_count) creado=\(.created_at) licencia=\(.license.spdx_id)"'
  echo "\$ commits en la rama principal de $r"
  gh api -i "repos/$r/commits?per_page=1" | grep -i '^link' | grep -o 'page=[0-9]*>; rel="last"' | grep -o '[0-9]*'
  echo "\$ contribuidores de $r"
  gh api "repos/$r/contributors?per_page=100&anon=1" --jq 'length'
done
echo '$ curl -s https://proxy.golang.org/go.laravel.com/@v/list   # versiones de Laravel Go'
for v in $(curl -s https://proxy.golang.org/go.laravel.com/@v/list | sort -V); do echo "$v $(curl -s https://proxy.golang.org/go.laravel.com/@v/$v.info | grep -o '"Time":"[^"]*"')"; done
echo '$ curl -s https://crates.io/api/v1/crates/laravel-rust   # versiones de Laravel Rust y descargas'
curl -s -A "fabrica-bench" https://crates.io/api/v1/crates/laravel-rust | python -c "import json,sys;d=json.load(sys.stdin);print('descargas', d['crate']['downloads']);[print(x['num'], x['created_at'][:16]) for x in reversed(d['versions'])]"
echo '```'
} > SALIDA-fuentes.md
