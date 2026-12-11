# SALIDA — madurez, versiones y comunidad (golandia 1090), 2026-12-09 13:07 UTC

```
$ curl -s "https://www.php.net/releases/index.php?json&max=1"   # última versión de PHP
8.6.0 19 Nov 2026 soportadas: 8.2,8.3,8.4,8.5,8.6
$ packagist laravel/framework   # última versión y descargas
v13.46.0 2026-12-08 · descargas 648696733 mensuales 31961869 paquetes que dependen 21848
$ packagist laravel/laravel   # última versión y descargas
v13.11.0 2026-09-30 · descargas 67072504 mensuales 764521 paquetes que dependen 1142
$ packagist laravel/octane   # última versión y descargas
v2.27.0 2026-12-07 · descargas 41865907 mensuales 3848816 paquetes que dependen 244
$ packagist livewire/livewire   # última versión y descargas
v4.4.12 2026-12-07 · descargas 135599252 mensuales 13264033 paquetes que dependen 3140
$ packagist laravel/horizon   # última versión y descargas
v5.52.0 2026-11-16 · descargas 130967170 mensuales 9033830 paquetes que dependen 311
$ curl -s https://packagist.org/packages/list.json?vendor=laravel | jq ".packageNames | length"   # paquetes oficiales de Laravel en Packagist
85
$ curl -s https://proxy.golang.org/go.laravel.com/@v/list   # versiones de Laravel Go (con su fecha)
v0.1.0 2026-12-02T17:44
v0.1.1 2026-12-03T00:11
v0.1.2 2026-12-03T17:09
v0.2.0 2026-12-04T00:09
v0.3.0 2026-12-08T19:37
$ curl -s https://go.dev/dl/?mode=json   # última versión de Go
go1.27.5
$ packagist: paquetes que dependen de laravel/framework (arriba, «paquetes que dependen»)
$ gh api repos/laravel/framework
estrellas=35413 forks=12197 issues+PR abiertos=100 creado=2013-01-10 licencia=MIT
$ commits en la rama principal de laravel/framework
43411
$ gh api repos/laravel/laravel
estrellas=85581 forks=25301 issues+PR abiertos=31 creado=2011-06-08 licencia=null
$ commits en la rama principal de laravel/laravel
7316
$ gh api repos/laravel/octane
estrellas=4059 forks=357 issues+PR abiertos=20 creado=2021-03-21 licencia=MIT
$ commits en la rama principal de laravel/octane
974
$ gh api repos/laravel/go-framework
estrellas=688 forks=137 issues+PR abiertos=117 creado=2026-11-10 licencia=MIT
$ commits en la rama principal de laravel/go-framework
1746
$ gh api repos/laravel/go
estrellas=1934 forks=82 issues+PR abiertos=16 creado=2026-11-10 licencia=MIT
$ commits en la rama principal de laravel/go
151
$ gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq .total_commits   # commits entre 0.2.0 y 0.3.0
253
$ gh api repos/laravel/go-framework/tarball/v0.3.0 | tar xz */docs; grep -ril <tema> docs | wc -l   # ¿la documentación de Laravel Go 0.3.0 lo menciona?
temas de la documentación: 70
livewire: 0 archivos
blade: 0 archivos
horizon: 0 archivos
telescope: 0 archivos
sanctum: 0 archivos
filament: 0 archivos
nova: 0 archivos
pulse: 0 archivos
cashier: 0 archivos
scout: 0 archivos
inertia: 37 archivos
reverb: 5 archivos
jinja: 0 archivos
```
