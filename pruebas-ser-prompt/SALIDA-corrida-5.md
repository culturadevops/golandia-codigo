# oh-my-posh (Go) contra Starship (Rust) · corrida 5

> 2026-12-03 12:06, candado tomado; producir vivo al empezar: ninguno. Regenerable con `python investigacion/pruebas_ser_prompt.py 5`. Contenedor con 2 CPU y 1 GiB; ajenos: ninguno; CPU de Windows: 3 %.

## 0 · Versiones y binarios

- `VERSION omp 33.4.2`
- `VERSION starship starship 1.27.0`
- `VERSION git git version 2.47.3`
- `BINARIO omp 14655648`
- `BINARIO starship 12565272`
- `REPO grande archivos=50000 cambiados=20 nuevos=10`
- `REPO chico archivos=200 cambiados=1 nuevos=1`

## 1 · ¿Qué dibuja cada uno? (texto sin colores)

| configuración | sitio | herramienta | prompt |
|---|---|---|---|
| equivalente | vacio | starship | `/w/vacio ❯` |
| equivalente | vacio | omp | `w/vacio ❯` |
| defecto | vacio | starship | `root in /w/vacio ⬢ [Docker] ❯` |
| defecto | vacio | omp | `  ]8;;file:/w/vacio\\vacio]8;;\\     ]0;bash in vacio` |
| equivalente | chico | starship | `chico on  main [!?] ❯` |
| equivalente | chico | omp | `w/chico main ?1 ~1 ❯` |
| defecto | chico | starship | `root in chico on  main [!?] ⬢ [Docker] ❯` |
| defecto | chico | omp | `  ]8;;file:/w/chico\\chico]8;;\\  main ≢  ?1 ~1     ]0;bash in chico` |
| equivalente | grande | starship | `grande on  main [!?] ❯` |
| equivalente | grande | omp | `w/grande main ?10 ~20 ❯` |
| defecto | grande | starship | `root in grande on  main [!?] ⬢ [Docker] ❯` |
| defecto | grande | omp | `  ]8;;file:/w/grande\\grande]8;;\\  main ≢  ?10 ~20     ]0;bash in grande` |

✅ En la configuración equivalente los dos muestran la carpeta, la rama `main`, que hay cambios y archivos nuevos, y el carácter del prompt.

## 2 · Tiempo de dibujar el prompt (hyperfine -N, 5 de calentamiento)

| configuración | sitio | herramienta | mediana ms | media ms | mín ms | máx ms |
|---|---|---|---:|---:|---:|---:|
| equivalente | vacio | starship | 1.0 | 1.3 | 0.9 | 17.5 |
| equivalente | vacio | omp | 2.7 | 3.5 | 2.3 | 43.3 |
| equivalente | chico | starship | 3.1 | 4.1 | 2.5 | 28.0 |
| equivalente | chico | omp | 4.3 | 4.6 | 3.5 | 13.5 |
| equivalente | grande | starship | 34.5 | 44.4 | 32.1 | 83.9 |
| equivalente | grande | omp | 23.4 | 37.3 | 20.4 | 78.5 |
| defecto | vacio | starship | 1.3 | 1.4 | 1.1 | 11.7 |
| defecto | vacio | omp | 3.3 | 3.3 | 3.0 | 3.6 |
| defecto | chico | starship | 3.0 | 3.1 | 2.6 | 4.1 |
| defecto | chico | omp | 4.7 | 4.7 | 4.2 | 5.5 |
| defecto | grande | starship | 33.5 | 41.0 | 31.8 | 57.4 |
| defecto | grande | omp | 25.9 | 38.7 | 21.5 | 77.5 |

## 3 · Memoria máxima y procesos que lanza (repo grande)

| configuración | herramienta | memoria máx. (mediana de 9) | procesos (execve) |
|---|---|---:|---|
| equivalente | starship | 22.0 MiB | 3: `2 git; 1 starship;` |
| equivalente | omp | 14.3 MiB | 2: `1 git; 1 oh-my-posh;` |
| defecto | starship | 23.5 MiB | 3: `2 git; 1 starship;` |
| defecto | omp | 14.4 MiB | 4: `2 git; 1 oh-my-posh; 1 who;` |

## 4 · Generar el init de bash (hyperfine -N)

- starship: mediana 0.8 ms (media 0.8 ms)
- omp: mediana 3.1 ms (media 3.1 ms)

> Terminó 2026-12-03 12:06. Producir vivo al terminar: ninguno. CPU de Windows: 11 %.
