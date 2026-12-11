# SALIDA — Laravel PHP contra Laravel Go · las 4 corridas juntas (golandia 1090), 2026-12-09 10:04

> Salida de `python investigacion/agregar_lpg.py 1 2 3 4`. Mediana de las medianas de cada corrida (cada una, mediana de 3 vueltas) y rango entre corridas. La máquina estaba compartida: ver la última columna.

| corrida | empezó | terminó | orden | CPU de Windows al empezar → al terminar | carga ajena (Unity/Carrera) |
|---:|---|---|---|---|---|
| 1 | 2026-12-09 08:13 | 2026-12-09 08:39 | PHP-FPM + nginx → Octane + FrankenPHP → Laravel Go | 45 % → 48 % | sin registro (empezó a las 09:17) |
| 2 | 2026-12-09 08:39 | 2026-12-09 09:05 | Laravel Go → Octane + FrankenPHP → PHP-FPM + nginx | 43 % → 59 % | sin registro (empezó a las 09:17) |
| 3 | 2026-12-09 09:17 | 2026-12-09 09:42 | PHP-FPM + nginx → Octane + FrankenPHP → Laravel Go | 3 % → 8 % | 103 de 141 muestras con Unity/Carrera vivos |
| 4 | 2026-12-09 09:42 | 2026-12-09 10:04 | Laravel Go → Octane + FrankenPHP → PHP-FPM + nginx | 10 % → 3 % | 47 de 124 muestras con Unity/Carrera vivos |

## Peticiones por segundo (mediana entre corridas · rango)

| ruta | PHP-FPM + nginx | Octane + FrankenPHP | Laravel Go | Go / Octane | Go / FPM |
|---|---:|---:|---:|---:|---:|
| hola | 1502 (1436-1861) [1457, 1436, 1547, 1861] | 4266 (4010-4605) [4010, 4514, 4019, 4605] | 91064 (70918-94729) [90630, 70918, 91497, 94729] | ×21.3 | ×60.6 |
| producto | 976 (852-1047) [942, 1011, 852, 1047] | 2242 (2059-2450) [2059, 2396, 2089, 2450] | 42520 (30512-45055) [41740, 30512, 45055, 43301] | ×19.0 | ×43.5 |
| crear | 730 (632-811) [690, 769, 632, 811] | 1158 (1063-1273) [1063, 1181, 1135, 1273] | 10518 (9772-11463) [10045, 9772, 10990, 11463] | ×9.1 | ×14.4 |
| invalido | 840 (801-943) [801, 856, 823, 943] | 1711 (1441-1747) [1441, 1719, 1703, 1747] | 25864 (18856-28680) [24045, 18856, 27682, 28680] | ×15.1 | ×30.8 |
| avisar | 766 (725-922) [738, 725, 793, 922] | 1466 (1344-1574) [1344, 1393, 1538, 1574] | 12257 (11227-12623) [11953, 11227, 12561, 12623] | ×8.4 | ×16.0 |

## p50 µs (mediana entre corridas · rango)

| ruta | PHP-FPM + nginx | Octane + FrankenPHP | Laravel Go |
|---|---:|---:|---:|
| hola | 19838 (16590-20588) | 7443 (6887-7878) | 207 (195-256) |
| producto | 31782 (29786-36723) | 14082 (12876-15339) | 546 (521-781) |
| crear | 43279 (38645-49632) | 27000 (24816-29519) | 2694 (2580-2940) |
| invalido | 36935 (33059-39400) | 18426 (18070-21775) | 912 (852-1344) |
| avisar | 40803 (34143-43365) | 21052 (19383-23442) | 2394 (2337-2604) |

## p99 µs (mediana entre corridas · rango)

| ruta | PHP-FPM + nginx | Octane + FrankenPHP | Laravel Go |
|---|---:|---:|---:|
| hola | 40070 (30394-42376) | 15382 (14076-16307) | 2571 (2338-3154) |
| producto | 54232 (45379-57648) | 20840 (17590-21162) | 3570 (3406-4642) |
| crear | 64509 (59263-73254) | 38189 (32113-48176) | 6585 (6093-7651) |
| invalido | 57274 (54761-65903) | 25378 (24332-29625) | 5378 (4230-6243) |
| avisar | 61257 (51306-65937) | 30821 (26252-35448) | 5714 (5568-6126) |

## CPU s por 10.000 peticiones (mediana entre corridas · rango)

| ruta | PHP-FPM + nginx | Octane + FrankenPHP | Laravel Go |
|---|---:|---:|---:|
| hola | 13.240 (10.664-13.718) | 4.362 (3.937-4.678) | 0.121 (0.107-0.169) |
| producto | 20.413 (18.979-23.374) | 8.277 (7.485-9.010) | 0.321 (0.298-0.470) |
| crear | 27.194 (24.396-31.404) | 13.753 (12.632-15.522) | 1.102 (1.033-1.454) |
| invalido | 23.711 (21.099-24.855) | 10.942 (10.690-13.049) | 0.631 (0.548-0.853) |
| avisar | 25.907 (21.453-27.347) | 10.188 (9.350-11.981) | 0.809 (0.771-1.082) |

## Lo demás (mediana entre corridas · rango)

| servidor | arranque ms | memoria en reposo MiB | memoria máx bajo carga MiB | cola 4 workers trabajos/s | cola 1 worker trabajos/s | imagen MB | construir en limpio s | tras cambiar s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| PHP-FPM + nginx | 347 (305-365) | 101.5 (101.2-101.6) | 151.3 (149.8-152.5) | 550 (526-625) | 188 (176-200) | 190 (190-190) | 1.8 (1.7-2.0) | 0.11 (0.09-0.13) |
| Octane + FrankenPHP | 507 (488-535) | 109.9 (109.0-112.7) | 130.0 (129.9-131.9) | 576 (554-623) | 212 (183-236) | 219 (219-219) | 1.8 (1.7-2.0) | 0.11 (0.09-0.13) |
| Laravel Go | 162 (144-177) | 6.0 (5.9-6.2) | 16.8 (16.4-17.0) | 806 (794-855) | 414 (390-443) | 56 (56-56) | 21.8 (19.0-25.4) | 0.24 (0.22-0.26) |

## Servidores de 2 CPU para 10.000 lecturas por segundo (con la mediana de «producto»)

- PHP-FPM + nginx: 976 lecturas/s por servidor → 11 servidor(es); uno aguanta ×0.10 de 10.000
- Octane + FrankenPHP: 2242 lecturas/s por servidor → 5 servidor(es); uno aguanta ×0.22 de 10.000
- Laravel Go: 42520 lecturas/s por servidor → 1 servidor(es); uno aguanta ×4.25 de 10.000
