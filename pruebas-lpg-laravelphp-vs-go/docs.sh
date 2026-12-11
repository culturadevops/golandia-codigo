#!/bin/bash
# docs.sh — golandia 1090. Qué temas tiene la documentación de Laravel Go v0.3.0 (viene en el repo laravel/go-framework) y
# qué dice de vistas, autenticación y despliegue. Todo en mktemp. → SALIDA-docs.md
T=$(mktemp -d)
{
echo "# SALIDA — la documentación de Laravel Go v0.3.0 (golandia 1090), $(date -u '+%Y-%m-%d %H:%M') UTC"
echo; echo '```'
echo '$ gh api repos/laravel/go-framework/tarball/v0.3.0 > gf.tgz && tar xzf gf.tgz "*/docs/*"'
(cd $T && gh api repos/laravel/go-framework/tarball/v0.3.0 > gf.tgz && tar xzf gf.tgz --wildcards '*/docs/*' 2>/dev/null)
D=$(ls -d $T/*/docs)
echo '$ ls docs/*.md | wc -l'
ls $D/*.md | wc -l
echo '$ ls docs | sed "s/.md$//" | paste -sd" "'
ls $D | sed 's/\.md$//' | paste -sd' '
for t in "html/template" "templ" "blade" "eloquent" "sanctum" "token" "passport" "socialite" "livewire" "octane" "horizon" "filament"; do
  echo "\$ grep -ril \"$t\" docs | wc -l"; grep -ril "$t" $D | wc -l
done
echo '```'
} > SALIDA-docs.md
rm -rf $T
cat SALIDA-docs.md
