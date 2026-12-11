# SALIDA — la documentación de Laravel Go v0.3.0 (golandia 1090), 2026-12-09 13:14 UTC

```
$ gh api repos/laravel/go-framework/tarball/v0.3.0 > gf.tgz && tar xzf gf.tgz "*/docs/*"
$ ls docs/*.md | wc -l
70
$ ls docs | sed "s/.md$//" | paste -sd" "
authentication authorization broadcasting cache configuration console context cookies csrf database deployment development documentation encryption errors events factories feature-flags filesystem handlers hashing head http-client images inertia installation lifecycle logging lottery mail middleware migrations model-relationships models notifications packages pagination passwords processes queries queues rate-limiting redis requests responses routing scheduling schema search seeding services session slack sms social-login strings structure tasks templates testing time tracing upgrade upgrading urls validation verification views vite websockets workflows
$ grep -ril "html/template" docs | wc -l
4
$ grep -ril "templ" docs | wc -l
27
$ grep -ril "blade" docs | wc -l
0
$ grep -ril "eloquent" docs | wc -l
0
$ grep -ril "sanctum" docs | wc -l
0
$ grep -ril "token" docs | wc -l
33
$ grep -ril "passport" docs | wc -l
0
$ grep -ril "socialite" docs | wc -l
0
$ grep -ril "livewire" docs | wc -l
0
$ grep -ril "octane" docs | wc -l
0
$ grep -ril "horizon" docs | wc -l
0
$ grep -ril "filament" docs | wc -l
0
```
