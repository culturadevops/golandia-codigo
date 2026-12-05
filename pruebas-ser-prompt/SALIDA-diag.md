# oh-my-posh contra Starship · diagnóstico del repo grande (2026-12-03)

> Imagen gl-ser-1016-prompt:1, --cpus 2 --memory 1g, candado tomado, sin producir vivo. Mismo repo grande que medir.sh (50.000 archivos, 20 cambiados, 10 nuevos).
> Fuente de Starship v1.27.0: Cargo.toml lleva `gix = { version = "0.89.0" ...}`; src/configs/git_status.rs tiene `use_git_executable: bool`.

## diag.sh · qué procesos git lanza cada uno (strace execve, con argumentos) y cuánto cuesta git solo

```
REPO grande archivos=50000
GIT starship ["git", "config", "-lz", "--show-origin", "--no-includes", "--show-scope", "--name-only"]
GIT starship ["/usr/bin/git", "-C", "/w/grande", "--git-dir", "/w/grande/.git", "-c", "core.fsmonitor=", "--work-tree", "/w/grande", "for-each-ref", "--format", "%(upstream) %(upstream:track)", "refs/heads/main"]
GIT omp ["/usr/bin/git", "-C", "/w/grande", "--no-optional-locks", "-c", "core.quotepath=false", "-c", "color.status=false", "status", "-unormal", "--branch", "--porcelain=2"]
TGIT git status --porcelain=2 (como Starship) | mediana_ms=21.466208
TGIT git status -unormal --branch --porcelain=2 (como omp) | mediana_ms=20.8852875
TGIT git rev-parse (barato) | mediana_ms=0.4924295
FIN
```

## diag2.sh · módulo por módulo (Starship) y desglose de cada herramienta

```
REPO grande archivos=50000
TMOD starship module directory | mediana_ms=1.6898135
TMOD starship module git_branch | mediana_ms=1.7087495
TMOD starship module git_status | mediana_ms=50.5203905
TMOD starship prompt (todo) | mediana_ms=37.19198
--- starship timings
TIMINGS 
TIMINGS  Here are the timings of modules in your prompt (>=1ms or output):
TIMINGS  git_status  -  50ms  -   "[!?] "
TIMINGS  character   -  <1ms  -   "❯ "
TIMINGS  directory   -  <1ms  -   "grande "
TIMINGS  git_branch  -  <1ms  -   "on  main "
--- oh-my-posh debug
DEBUG Segments:
DEBUG ConsoleTitle(false) -   0 ms
DEBUG Path(true)         -   0 ms
DEBUG Git(true)          -  20 ms
DEBUG Status(true)       -   0 ms
DEBUG Run duration: 22.376312ms
DEBUG Cache path: /root/.cache/oh-my-posh
DEBUG Config path: /cfg/omp.json
DEBUG [TRACE] 17:08:52.682 store.go:](session prompt_count_cache) - 12.865µs
DEBUG [TRACE] 17:08:52.682 terminal.go:setPromptCount() - 16.901µs
DEBUG [TRACE] 17:08:52.682 terminal.go:setPwd() - 14.491µs
DEBUG [TRACE] 17:08:52.682 terminal.go:Getenv(POSH_MAX_COLUMNS_LESS) - 3.085µs
DEBUG [TRACE] 17:08:52.682 terminal.go:Init() - 40.4µs
DEBUG [TRACE] 17:08:52.682 path.go:Path() - 176.284µs
DEBUG [TRACE] 17:08:52.682 store.go:init(device omp.cache) - 198.294µs
DEBUG [TRACE] 17:08:52.682 init.go:SessionID() - 19.26µs
DEBUG [TRACE] 17:08:52.682 path.go:Path() - 37ns
DEBUG [TRACE] 17:08:52.682 store.go:init(session .607e6b98-03ec-4eb0-84d4-c89b3b0fa862.omp.cache) - 15.546µs
DEBUG [TRACE] 17:08:52.682 load.go:resolveConfigLocation() - 5.506µs
DEBUG [TRACE] 17:08:52.682 store.go:](device DSC_CONFIGURATION) - 5.753µs
DEBUG [TRACE] 17:08:52.683 load.go:read() - 267.26µs
DEBUG [TRACE] 17:08:52.683 store.go:](session toggle_cache) - 13.737µs
DEBUG [TRACE] 17:08:52.683 store.go:](session toggle_cache) - 4.763µs
DEBUG [TRACE] 17:08:52.683 store.go:](device DSC_CONFIGURATION) - 6.227µs
DEBUG [TRACE] 17:08:52.683 load.go:Parse() - 329.374µs
DEBUG [TRACE] 17:08:52.683 load.go:Load() - 331.779µs
DEBUG [TRACE] 17:08:52.683 store.go:](session template_cache) - 3.64µs
DEBUG [TRACE] 17:08:52.683 cache.go:restoreCache() - 9.842µs
DEBUG [TRACE] 17:08:52.683 terminal.go:StatusCodes() - 52ns
DEBUG [TRACE] 17:08:52.683 store.go:](device is_wsl) - 3.12µs
FIN
```

## diag3.sh · Starship con `[git_status] use_git_executable = true`

```
REPO grande archivos=50000
PROMPT gix |grande on  main [!?] ❯ |
PROMPT conexe |grande on  main [!?] ❯ |
GIT conexe ["git", "config", "-lz", "--show-origin", "--no-includes", "--show-scope", "--name-only"]
GIT conexe ["/usr/bin/git", "-C", "/w/grande", "--git-dir", "/w/grande/.git", "-c", "core.fsmonitor=", "--work-tree", "/w/grande", "status", "--porcelain=2", "--branch"]
TEXE vuelta=1 starship (gix, por defecto) | mediana_ms=42.828973500000004 media_ms=50.033148166666656
TEXE vuelta=1 starship (use_git_executable) | mediana_ms=23.551537000000003 media_ms=37.79448106666667
TEXE vuelta=1 oh-my-posh | mediana_ms=24.424591500000002 media_ms=38.262803250000005
TEXE vuelta=2 starship (gix, por defecto) | mediana_ms=34.99477300000001 media_ms=42.49935216666667
TEXE vuelta=2 starship (use_git_executable) | mediana_ms=24.9715015 media_ms=38.59422224999999
TEXE vuelta=2 oh-my-posh | mediana_ms=30.340398 media_ms=40.78166068333333
FIN
```
