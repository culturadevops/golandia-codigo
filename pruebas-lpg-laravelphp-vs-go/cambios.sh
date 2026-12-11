#!/bin/bash
# cambios.sh — golandia 1090. Qué trae Laravel Go v0.3.0 frente a la v0.2.0 que usó el 1087, y si la app del 1087 necesitó
# cambios. → SALIDA-cambios.md
{
echo "# SALIDA — Laravel Go v0.2.0 → v0.3.0 (golandia 1090), $(date -u '+%Y-%m-%d %H:%M') UTC"
echo; echo '```'
echo '$ gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq .total_commits'
gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq .total_commits
echo '$ gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq ".commits[].commit.message" | grep -i -E "^(optimize|use skip locked)"'
gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq '.commits[].commit.message | split("\n")[0]' | grep -i -E "^(optimize|use skip locked)"
echo '$ diff <(tail -n +5 ../pruebas-lgr-laravelgo-vs-rust/app-go.sh) <(tail -n +5 app-go.sh) && echo "app-go.sh: el mismo código que en el 1087 (v0.2.0)"'
diff <(tail -n +5 ../pruebas-lgr-laravelgo-vs-rust/app-go.sh) <(tail -n +5 app-go.sh) && echo "app-go.sh: el mismo código que en el 1087 (v0.2.0)"
echo '$ grep go.laravel.com ../pruebas-lgr-laravelgo-vs-rust/app-go/go.mod app-go/go.mod'
grep go.laravel.com ../pruebas-lgr-laravelgo-vs-rust/app-go/go.mod app-go/go.mod
echo "$ ls app-go/.agents/skills   # el esqueleto trae skills para agentes, entre ellas la de actualizar"
ls app-go/.agents/skills
echo '```'
} > SALIDA-cambios.md
cat SALIDA-cambios.md
