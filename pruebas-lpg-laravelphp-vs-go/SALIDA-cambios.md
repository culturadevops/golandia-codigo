# SALIDA — Laravel Go v0.2.0 → v0.3.0 (golandia 1090), 2026-12-09 13:41 UTC

```
$ gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq .total_commits
253
$ gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq ".commits[].commit.message" | grep -i -E "^(optimize|use skip locked)"
Optimize request, validation, database, and model hot paths (#473)
Use SKIP LOCKED in the database queue driver
$ diff <(tail -n +5 ../pruebas-lgr-laravelgo-vs-rust/app-go.sh) <(tail -n +5 app-go.sh) && echo "app-go.sh: el mismo código que en el 1087 (v0.2.0)"
app-go.sh: el mismo código que en el 1087 (v0.2.0)
$ grep go.laravel.com ../pruebas-lgr-laravelgo-vs-rust/app-go/go.mod app-go/go.mod
../pruebas-lgr-laravelgo-vs-rust/app-go/go.mod:require go.laravel.com v0.2.0
app-go/go.mod:require go.laravel.com v0.3.0
$ ls app-go/.agents/skills   # el esqueleto trae skills para agentes, entre ellas la de actualizar
auth-and-authorization
database-and-models
inertia-frontend
queues-and-workflows
testing-laravel-go-apps
upgrading-laravel-go
validation-and-input
writing-laravel-go-apps
```
