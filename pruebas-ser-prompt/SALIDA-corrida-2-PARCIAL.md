# ⚠️ PARCIAL — esta corrida NO cuenta

- había un `fab.py producir 1015` vivo (pid 23132) durante toda la corrida: el guion no esperaba a que terminara.

# oh-my-posh (Go) contra Starship (Rust) · corrida 2

> 2026-12-02 17:46, candado tomado; producir vivo al empezar: ['23132']. Regenerable con `python investigacion/pruebas_ser_prompt.py 2`. Contenedor con 2 CPU y 1 GiB; ajenos: ninguno; CPU de Windows: 1 %.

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
| equivalente | vacio | starship | 1.4 | 2.2 | 1.0 | 44.7 |
| equivalente | vacio | omp | 3.1 | 4.1 | 2.5 | 35.3 |
| equivalente | chico | starship | 3.6 | 4.3 | 2.8 | 24.9 |
| equivalente | chico | omp | 4.2 | 4.6 | 3.8 | 9.6 |
| equivalente | grande | starship | 37.8 | 47.8 | 33.1 | 86.7 |
| equivalente | grande | omp | 28.6 | 41.9 | 22.5 | 77.7 |
| defecto | vacio | starship | 1.4 | 1.8 | 1.1 | 20.0 |
| defecto | vacio | omp | 3.7 | 3.7 | 3.2 | 4.5 |
| defecto | chico | starship | 2.8 | 2.9 | 2.6 | 3.4 |
| defecto | chico | omp | 5.0 | 5.1 | 4.4 | 7.1 |
| defecto | grande | starship | 36.2 | 43.6 | 33.0 | 60.4 |
| defecto | grande | omp | 28.1 | 42.5 | 22.8 | 77.6 |

## 3 · Memoria máxima y procesos que lanza (repo grande)

| configuración | herramienta | memoria máx. (mediana de 9) | procesos (execve) |
|---|---|---:|---|
| equivalente | starship | 21.9 MiB | 3: `2 git; 1 starship;` |
| equivalente | omp | 14.3 MiB | 2: `1 git; 1 oh-my-posh;` |
| defecto | starship | 23.5 MiB | 3: `2 git; 1 starship;` |
| defecto | omp | 14.3 MiB | 4: `2 git; 1 oh-my-posh; 1 who;` |

## 4 · Generar el init de bash (hyperfine -N)

- starship: mediana 0.9 ms (media 1.0 ms)
- omp: mediana 3.3 ms (media 3.4 ms)

> Terminó 2026-12-02 17:47. Producir vivo al terminar: ['23132']. CPU de Windows: 0 %.
