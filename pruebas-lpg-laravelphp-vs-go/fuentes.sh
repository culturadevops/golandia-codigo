#!/bin/bash
export PYTHONUTF8=1
# fuentes.sh — golandia 1090. Madurez y comunidad con datos verificables: API de GitHub (gh), Packagist, proxy.golang.org y
# php.net. → SALIDA-fuentes.md
{
echo "# SALIDA — madurez, versiones y comunidad (golandia 1090), $(date -u '+%Y-%m-%d %H:%M') UTC"
echo; echo '```'
echo '$ curl -s "https://www.php.net/releases/index.php?json&max=1"   # última versión de PHP'
curl -s "https://www.php.net/releases/index.php?json&version=8" | python -c "import json,sys;d=json.load(sys.stdin);print(d['version'], d['date'], 'soportadas:', ','.join(d.get('supported_versions',[])))"
for p in laravel/framework laravel/laravel laravel/octane livewire/livewire laravel/horizon; do
  echo "\$ packagist $p   # última versión y descargas"
  v=$(curl -s https://repo.packagist.org/p2/$p.json | python -c "import json,sys;d=json.load(sys.stdin)['packages']['$p'][0];print(d['version'], d['time'][:10])")
  dl=$(curl -s https://packagist.org/packages/$p.json | python -c "import json,sys;d=json.load(sys.stdin)['package'];print('descargas', d['downloads']['total'], 'mensuales', d['downloads']['monthly'], 'paquetes que dependen', d.get('dependents'))")
  echo "$v · $dl"
done
echo '$ curl -s https://packagist.org/packages/list.json?vendor=laravel | jq ".packageNames | length"   # paquetes oficiales de Laravel en Packagist'
curl -s "https://packagist.org/packages/list.json?vendor=laravel" | python -c "import json,sys;print(len(json.load(sys.stdin)['packageNames']))"
echo '$ curl -s https://proxy.golang.org/go.laravel.com/@v/list   # versiones de Laravel Go (con su fecha)'
for v in $(curl -s https://proxy.golang.org/go.laravel.com/@v/list | sort -V); do curl -s https://proxy.golang.org/go.laravel.com/@v/$v.info | python -c "import json,sys;d=json.load(sys.stdin);print(d['Version'], d['Time'][:16])"; done
echo '$ curl -s https://go.dev/dl/?mode=json   # última versión de Go'
curl -s 'https://go.dev/dl/?mode=json' | python -c "import json,sys;print(json.load(sys.stdin)[0]['version'])"
echo '$ packagist: paquetes que dependen de laravel/framework (arriba, «paquetes que dependen»)'
for r in laravel/framework laravel/laravel laravel/octane laravel/go-framework laravel/go; do
  echo "\$ gh api repos/$r"
  gh api repos/$r --jq '"estrellas=\(.stargazers_count) forks=\(.forks_count) issues+PR abiertos=\(.open_issues_count) creado=\(.created_at[:10]) licencia=\(.license.spdx_id)"'
  echo "\$ commits en la rama principal de $r"
  gh api -i "repos/$r/commits?per_page=1" | grep -i '^link' | grep -o 'page=[0-9]*>; rel="last"' | grep -o '[0-9]*'
done
echo '$ gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq .total_commits   # commits entre 0.2.0 y 0.3.0'
gh api repos/laravel/go-framework/compare/v0.2.0...v0.3.0 --jq .total_commits
echo '$ gh api repos/laravel/go-framework/tarball/v0.3.0 | tar xz */docs; grep -ril <tema> docs | wc -l   # ¿la documentación de Laravel Go 0.3.0 lo menciona?'
T=$(mktemp -d); (cd $T && gh api repos/laravel/go-framework/tarball/v0.3.0 > rf.tgz && tar xzf rf.tgz --wildcards '*/docs/*' 2>/dev/null)
D=$(ls -d $T/*/docs); echo "temas de la documentación: $(ls $D/*.md | wc -l)"
for t in livewire blade horizon telescope sanctum filament nova pulse cashier scout inertia reverb jinja; do echo "$t: $(grep -ril "$t" $D | wc -l) archivos"; done
rm -rf $T
echo '```'
} > SALIDA-fuentes.md
