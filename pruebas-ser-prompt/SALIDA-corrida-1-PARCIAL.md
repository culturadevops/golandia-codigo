# ⚠️ PARCIAL — esta corrida NO cuenta

- había un `fab.py producir 1015` vivo (pid 23132) durante toda la corrida: el guion no esperaba a que terminara.

# oh-my-posh (Go) contra Starship (Rust) · corrida 1

> 2026-12-02 17:46, candado tomado; producir vivo al empezar: ['23132']. Regenerable con `python investigacion/pruebas_ser_prompt.py 1`. Contenedor con 2 CPU y 1 GiB; ajenos: ninguno; CPU de Windows: 9 %.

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
| equivalente | vacio | starship | 1.1 | 1.6 | 1.0 | 28.4 |
| equivalente | vacio | omp | 3.1 | 3.9 | 2.6 | 39.9 |
| equivalente | chico | starship | 3.6 | 4.4 | 2.6 | 23.1 |
| equivalente | chico | omp | 4.6 | 5.1 | 3.7 | 15.4 |
| equivalente | grande | starship | 35.9 | 45.1 | 33.1 | 82.8 |
| equivalente | grande | omp | 27.6 | 42.3 | 22.7 | 76.3 |
| defecto | vacio | starship | 1.5 | 1.8 | 1.2 | 17.8 |
| defecto | vacio | omp | 3.5 | 3.6 | 3.2 | 4.4 |
| defecto | chico | starship | 3.1 | 3.2 | 2.6 | 4.2 |
| defecto | chico | omp | 5.1 | 5.3 | 4.5 | 7.9 |
| defecto | grande | starship | 37.5 | 43.7 | 33.1 | 62.5 |
| defecto | grande | omp | 27.7 | 42.4 | 22.9 | 76.0 |

## 3 · Memoria máxima y procesos que lanza (repo grande)

| configuración | herramienta | memoria máx. (mediana de 9) | procesos (execve) |
|---|---|---:|---|
| equivalente | starship | 21.8 MiB | 3: `2 git; 1 starship;` |
| equivalente | omp | 14.2 MiB | 2: `1 git; 1 oh-my-posh;` |
| defecto | starship | 23.5 MiB | 3: `2 git; 1 starship;` |
| defecto | omp | 14.3 MiB | 4: `2 git; 1 oh-my-posh; 1 who;` |

## 4 · Generar el init de bash (hyperfine -N)

- starship: mediana 0.9 ms (media 1.0 ms)
- omp: mediana 3.2 ms (media 3.2 ms)

> Terminó 2026-12-02 17:46. Producir vivo al terminar: ['23132']. CPU de Windows: 7 %.
