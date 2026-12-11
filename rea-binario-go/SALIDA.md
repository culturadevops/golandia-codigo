# SALIDA del banco — 2026-12-09T02:14Z

## 1. Versiones
```
$ rea --version; go version; garble version | head -1; rizin -v | head -1; go version -m /root/go/bin/redress | grep -m1 -E '^\s+mod'; grep application.version= /opt/ghidra/Ghidra/application.properties; java -version 2>&1 | head -1
7.0.0
go version go1.27.5 linux/amd64
mvdan.cc/garble v0.18.0
rizin 0.9.1 @ linux-x86-64
	mod	github.com/goretk/redress	v1.2.105	h1:ZFm40EzcXDTb6wAeF5lvgcDM1xiRWf5jt+hd44qslzM=
application.version=12.2
openjdk version "25.0.5.1" 2026-11-17 LTS
```

## 2. Compilar el mismo programa de cuatro maneras
```
$ bash /banco/compilar.sh
6635644 tienda-garble
15941756 tienda-garble-max
8646571 tienda-normal
5857440 tienda-sw-trimpath
```

## 3. tienda-normal

### 3.1 strings (lo clásico)
```
$ for s in gl_demo_NO_ES_REAL pagos.interno cupones.Valido /banco/app; do printf '%-20s %s\n' $s $(strings /banco/bin/tienda-normal | grep -c $s); done
gl_demo_NO_ES_REAL   1
pagos.interno        1
cupones.Valido       1
/banco/app           2
```

### 3.2 go version -m
```
$ go version -m /banco/bin/tienda-normal | head -12
/banco/bin/tienda-normal: go1.27.5
	path	tienda.golandia.test/precios
	mod	tienda.golandia.test/precios	(devel)	
	build	-buildmode=exe
	build	-compiler=gc
	build	CGO_ENABLED=0
	build	GOARCH=amd64
	build	GOOS=linux
	build	GOAMD64=v1
```

### 3.3 redress source
```
$ redress source /banco/bin/tienda-normal | head -8
Package main: /banco/app
File: main.go	
	manejarPrecio Lines: 23 to 32 (9)	
	manejarAdmin Lines: 32 to 40 (8)	
	main Lines: 40 to 45 (5)	
```

### 3.4 REA: inspect-go-binary
```
$ rea inspect-go-binary /banco/bin/tienda-normal --include-string-literals --detail complete --json > /tmp/go.json; jq -c '.normalized_result.build_info | if . == null then null else {go: .go_version, settings: [.module.settings[] | .key + "=" + .value]} end' /tmp/go.json; jq -r '.normalized_result.string_literals.items[].value' /tmp/go.json | grep -c -E 'gl_demo|pagos.interno'
{"go":"go1.27.5","settings":["-buildmode=exe","-compiler=gc","CGO_ENABLED=0","GOARCH=amd64","GOOS=linux","GOAMD64=v1"]}
1
```

### 3.5 REA + Rizin: quién usa la cabecera X-Clave
X-Clave en 0x00692833, la usa la instrucción 0x628f80

```
$ rea execute-rizin-command /banco/bin/tienda-normal 'pd 6 @ 0x628f80' --json | jq -r .normalized_result.stdout | sed -E 's/ +/ /g' | cut -c1-150
 0x00628f80 lea rbx, qword [0x00692833] ; header.go:50 return textproto.MIMEHeader(h).Get(key) ; "X-Clave/preciofloat32float64TrailerRefererhttp://Upg
 0x00628f87 mov ecx, 0x07
 0x00628f8c call sym.net_textproto.MIMEHeader.Get
 0x00628f91 cmp rbx, 0x1d ; main.go:20 return r.Header.Get("X-Clave") == claveAdmin ; 29
 ,=< 0x00628f95 jnz 0x628fcc
 | 0x00628f97 lea rbx, qword [0x0069b35b] ; "gl_demo_NO_ES_REAL_7f3a9c2e51Mon, 02 Jan 2006 15:04:05 GMTHTTP/1.1 %d %s: %s%s%d %s: %shttp: panic servin

```

### 3.6 REA + Ghidra: nombres de funciones del programa
```
$ rea search /banco/bin/tienda-normal '^main\.' --mode regex --kind procedures --provider ghidra --json | jq -r '.normalized_result | length, (.[] | .value)'
3
main.manejarPrecio
main.manejarAdmin
main.main
```

### 3.7 REA + Ghidra: descompilar el manejador de /precio (el que lee "cupon")
"cupon" en 0x006923b2, la usa la instrucción 0x628d65, dentro de la función que empieza en 0x00628d00

```
$ jq -r '.normalized_result' /banco/evidencia/dec-tienda-normal.json | grep -n -E '0x4f47|== 0x11|- 0x30|0x55|/ 100' | cut -c1-140
57:  if (((extraout_RBX_00 == (internal_abi_Type *)&DAT_00000008) && (*extraout_RAX_00 == 0x4f47)) &&
73:      if (9 < (dword)(dVar4 - 0x30)) {
77:      iVar3 = iVar3 + (sdword)(dVar4 - 0x30);
79:    bVar5 = iVar3 == 0x11;
86:    piVar2 = (internal_abi_Type *)((int)piVar6 * 0x55);
```

### 3.8 Un modelo local (Ollama) lee ese pseudocódigo
```
$ node /banco/preguntar_ollama.mjs /banco/evidencia/dec-tienda-normal.json
El parámetro 'cupon' debe cumplir con la siguiente regla para que se aplique el descuento:

1. El valor de 'cupon' debe ser igual a "11".

2. El descuento aplicado es un 10% (10/100 = 0.10).
```

## 3. tienda-sw-trimpath

### 3.1 strings (lo clásico)
```
$ for s in gl_demo_NO_ES_REAL pagos.interno cupones.Valido /banco/app; do printf '%-20s %s\n' $s $(strings /banco/bin/tienda-sw-trimpath | grep -c $s); done
gl_demo_NO_ES_REAL   1
pagos.interno        1
cupones.Valido       1
/banco/app           0
```

### 3.2 go version -m
```
$ go version -m /banco/bin/tienda-sw-trimpath | head -12
/banco/bin/tienda-sw-trimpath: go1.27.5
	path	tienda.golandia.test/precios
	mod	tienda.golandia.test/precios	(devel)	
	build	-buildmode=exe
	build	-compiler=gc
	build	-trimpath=true
	build	CGO_ENABLED=0
	build	GOARCH=amd64
	build	GOOS=linux
	build	GOAMD64=v1
```

### 3.3 redress source
```
$ redress source /banco/bin/tienda-sw-trimpath | head -8
Package main: tienda.golandia.test/precios
File: main.go	
	manejarPrecio Lines: 23 to 32 (9)	
	manejarAdmin Lines: 32 to 40 (8)	
	main Lines: 40 to 45 (5)	
```

### 3.4 REA: inspect-go-binary
```
$ rea inspect-go-binary /banco/bin/tienda-sw-trimpath --include-string-literals --detail complete --json > /tmp/go.json; jq -c '.normalized_result.build_info | if . == null then null else {go: .go_version, settings: [.module.settings[] | .key + "=" + .value]} end' /tmp/go.json; jq -r '.normalized_result.string_literals.items[].value' /tmp/go.json | grep -c -E 'gl_demo|pagos.interno'
{"go":"go1.27.5","settings":["-buildmode=exe","-compiler=gc","-trimpath=true","CGO_ENABLED=0","GOARCH=amd64","GOOS=linux","GOAMD64=v1"]}
1
```

### 3.5 REA + Rizin: quién usa la cabecera X-Clave
X-Clave en 0x00692833, la usa la instrucción 0x628f80

```
$ rea execute-rizin-command /banco/bin/tienda-sw-trimpath 'pd 6 @ 0x628f80' --json | jq -r .normalized_result.stdout | sed -E 's/ +/ /g' | cut -c1-150
 0x00628f80 lea rbx, qword [0x00692833] ; "X-Clave/preciofloat32float64TrailerRefererhttp://UpgradechunkednosniffCreatedIM UsedfstatatinvaliduintptrCh
 0x00628f87 mov ecx, 0x07
 0x00628f8c call 0x5c9c40
 0x00628f91 cmp rbx, 0x1d ; 29
 ,=< 0x00628f95 jnz 0x628fcc
 | 0x00628f97 lea rbx, qword [0x0069b35b] ; "gl_demo_NO_ES_REAL_7f3a9c2e51Mon, 02 Jan 2006 15:04:05 GMTHTTP/1.1 %d %s: %s%s%d %s: %shttp: panic servin

```

### 3.6 REA + Ghidra: nombres de funciones del programa
```
$ rea search /banco/bin/tienda-sw-trimpath '^main\.' --mode regex --kind procedures --provider ghidra --json | jq -r '.normalized_result | length, (.[] | .value)'
0
```

### 3.7 REA + Ghidra: descompilar el manejador de /precio (el que lee "cupon")
"cupon" en 0x006923b2, la usa la instrucción 0x628d65, dentro de la función que empieza en 0x00628d00

```
$ jq -r '.normalized_result' /banco/evidencia/dec-tienda-sw-trimpath.json | grep -n -E '0x4f47|== 0x11|- 0x30|0x55|/ 100' | cut -c1-140
```

### 3.8 Un modelo local (Ollama) lee ese pseudocódigo
```
$ node /banco/preguntar_ollama.mjs /banco/evidencia/dec-tienda-sw-trimpath.json
REA no devolvió pseudocódigo: 0x00628d00 is a mapped analysis address that holds no disassembled code and no procedure. Read as a file offset instead: File offset 0x00628d00 has no loaded source mapping for the admitted target file; Ghidra image base: 0x400000. Inspect mappings with rea inspect-native-load-image <path> --provider ghidra --json or MCP inspect_native_load_image.
```

## 3. tienda-garble

### 3.1 strings (lo clásico)
```
$ for s in gl_demo_NO_ES_REAL pagos.interno cupones.Valido /banco/app; do printf '%-20s %s\n' $s $(strings /banco/bin/tienda-garble | grep -c $s); done
gl_demo_NO_ES_REAL   1
pagos.interno        1
cupones.Valido       0
/banco/app           0
```

### 3.2 go version -m
```
$ go version -m /banco/bin/tienda-garble | head -12
/banco/bin/tienda-garble: unknown
```

### 3.3 redress source
```
$ redress source /banco/bin/tienda-garble | head -8
```

### 3.4 REA: inspect-go-binary
```
$ rea inspect-go-binary /banco/bin/tienda-garble --include-string-literals --detail complete --json > /tmp/go.json; jq -c '.normalized_result.build_info | if . == null then null else {go: .go_version, settings: [.module.settings[] | .key + "=" + .value]} end' /tmp/go.json; jq -r '.normalized_result.string_literals.items[].value' /tmp/go.json | grep -c -E 'gl_demo|pagos.interno'
{"go":"unknown","settings":[]}
0
```

### 3.5 REA + Rizin: quién usa la cabecera X-Clave
X-Clave en 0x00694d35, la usa la instrucción 0x629560

```
$ rea execute-rizin-command /banco/bin/tienda-garble 'pd 6 @ 0x629560' --json | jq -r .normalized_result.stdout | sed -E 's/ +/ /g' | cut -c1-150
 0x00629560 lea rbx, qword [0x00694d35] ; "X-Clave/preciofloat32float64Refererhttp://UpgradechunkednosniffCreatedIM UsedfstatatinvaliduintptrChanDir V
 0x00629567 mov ecx, 0x07
 0x0062956c call 0x5ca1a0
 0x00629571 cmp rbx, 0x1d ; 29
 ,=< 0x00629575 jnz 0x6295ac
 | 0x00629577 lea rbx, qword [0x006a378d] ; "gl_demo_NO_ES_REAL_7f3a9c2e51Mon, 02 Jan 2006 15:04:05 GMTHTTP/1.1 %d %s: %s%s%d %s: %shttp: panic servin

```

### 3.6 REA + Ghidra: nombres de funciones del programa
```
$ rea search /banco/bin/tienda-garble '^main\.' --mode regex --kind procedures --provider ghidra --json | jq -r '.normalized_result | length, (.[] | .value)'
0
```

### 3.7 REA + Ghidra: descompilar el manejador de /precio (el que lee "cupon")
"cupon" en 0x00693710, la usa la instrucción 0x629345, dentro de la función que empieza en 0x006292e0

```
$ jq -r '.normalized_result' /banco/evidencia/dec-tienda-garble.json | grep -n -E '0x4f47|== 0x11|- 0x30|0x55|/ 100' | cut -c1-140
45:  if (((auVar10._8_8_ == 8) && (*psVar4 == 0x4f47)) && ((char)psVar4[1] == 'L')) {
58:      if (9 < (dword)(dVar2 - 0x30)) {
62:      iVar5 = iVar5 + (sdword)(dVar2 - 0x30);
64:    bVar9 = iVar5 == 0x11;
71:    iVar6 = iVar6 * 0x55;
```

### 3.8 Un modelo local (Ollama) lee ese pseudocódigo
```
$ node /banco/preguntar_ollama.mjs /banco/evidencia/dec-tienda-garble.json
El parámetro 'cupon' debe cumplir con las siguientes reglas para que se aplique el descuento:

1. El cupón debe comenzar con la letra 'O' seguida de la letra 'G'.
2. El cupón debe tener exactamente 5 caracteres adicionales después de 'OG'.
3. Los 5 caracteres adicionales deben ser dígitos (0-9).
4. La suma de estos 5 dígitos debe ser igual a 17.

Si todas estas condiciones se cumplen, se aplicará un descuento del 85% (el valor 0x55 en hexadecimal es 85 en decimal).
```

## 3. tienda-garble-max

### 3.1 strings (lo clásico)
```
$ for s in gl_demo_NO_ES_REAL pagos.interno cupones.Valido /banco/app; do printf '%-20s %s\n' $s $(strings /banco/bin/tienda-garble-max | grep -c $s); done
gl_demo_NO_ES_REAL   0
pagos.interno        0
cupones.Valido       0
/banco/app           0
```

### 3.2 go version -m
```
$ go version -m /banco/bin/tienda-garble-max | head -12
/banco/bin/tienda-garble-max: unknown
```

### 3.3 redress source
```
$ redress source /banco/bin/tienda-garble-max | head -8
```

### 3.4 REA: inspect-go-binary
```
$ rea inspect-go-binary /banco/bin/tienda-garble-max --include-string-literals --detail complete --json > /tmp/go.json; jq -c '.normalized_result.build_info | if . == null then null else {go: .go_version, settings: [.module.settings[] | .key + "=" + .value]} end' /tmp/go.json; jq -r '.normalized_result.string_literals.items[].value' /tmp/go.json | grep -c -E 'gl_demo|pagos.interno'
{"go":"unknown","settings":[]}
0
```

### 3.5 REA + Rizin: quién usa la cabecera X-Clave
X-Clave en 0x00d98ef1, la usa la instrucción 0xd2b132

```
$ rea execute-rizin-command /banco/bin/tienda-garble-max 'pd 6 @ 0xd2b132' --json | jq -r .normalized_result.stdout | sed -E 's/ +/ /g' | cut -c1-150
 0x00d2b132 lea rbx, qword [0x00d98ef1] ; "X-Clave/preciofloat32float64Refererhttp://UpgradechunkednosniffCreatedIM UsedfstatatinvaliduintptrChanDir V
 0x00d2b139 mov ecx, 0x07
 0x00d2b13e nop
 0x00d2b140 call 0xa9e600
 0x00d2b145 mov qword [rsp+0x20], rbx
 0x00d2b14a mov qword [rsp+0x28], rax

```

### 3.6 REA + Ghidra: nombres de funciones del programa
```
$ rea search /banco/bin/tienda-garble-max '^main\.' --mode regex --kind procedures --provider ghidra --json | jq -r '.normalized_result | length, (.[] | .value)'
0
```

### 3.7 REA + Ghidra: descompilar el manejador de /precio (el que lee "cupon")
"cupon" en 0x00d97752, la usa la instrucción 0xd2b225, dentro de la función que empieza en 0x00d2b1c0

```
$ jq -r '.normalized_result' /banco/evidencia/dec-tienda-garble-max.json | grep -n -E '0x4f47|== 0x11|- 0x30|0x55|/ 100' | cut -c1-140
49:  if (((auVar10._8_8_ == 8) && (*psVar4 == 0x4f47)) && ((char)psVar4[1] == 'L')) {
62:      if (9 < (dword)(dVar2 - 0x30)) {
66:      iVar5 = iVar5 + (sdword)(dVar2 - 0x30);
68:    bVar9 = iVar5 == 0x11;
75:    iVar6 = iVar6 * 0x55;
```

### 3.8 Un modelo local (Ollama) lee ese pseudocódigo
```
$ node /banco/preguntar_ollama.mjs /banco/evidencia/dec-tienda-garble-max.json
El parámetro 'cupon' debe cumplir con las siguientes reglas para aplicar el descuento:

1. El cupón debe comenzar con la letra 'O' seguida de la letra 'G'.
2. El cupón debe tener exactamente 5 dígitos después de las letras 'OG'.
3. La suma de estos 5 dígitos debe ser igual a 17.

Si todas estas condiciones se cumplen, se aplicará un descuento del 80%.
```

## 4. Ejecutar el más ofuscado y mirar su memoria

> ⚠️ MEDICIÓN CONTAMINADA, NO USAR: `pgrep -f` devolvió dos PID (el servidor y el bash que lo lanzó, cuya línea de órdenes contiene el propio patrón). La buena está en SALIDA-extra.md §6.
```
$ cd /banco/bin && (./tienda-garble-max >/tmp/log 2>&1 &) && sleep 1 && curl -s -H 'X-Clave: adivina' localhost:8080/admin && curl -s 'localhost:8080/precio?total=1000&cupon=GOL12347' && P=$(pgrep -f tienda-garble-max) && gcore -o /tmp/core $P >/dev/null 2>&1 && strings /tmp/core.$P | grep -o -E 'gl_demo_NO_ES_REAL[A-Za-z0-9_]*|https://pagos[a-z./0-9]*' | sort | uniq -c; kill $P
prohibido
850
strings: '4921': No such file
      5 gl_demo_NO_ES_REAL
      6 https://pagos
```

## 5. Comprobación de la regla del cupón contra el programa
```
$ cd /banco/bin && (./tienda-normal >/tmp/log2 2>&1 &) && sleep 1 && for c in GOL12347 GOL99999 GOL00000 XYZ12347; do printf '%s -> ' $c; curl -s "localhost:8080/precio?total=1000&cupon=$c"; done; pkill -f tienda-normal
GOL12347 -> 850
GOL99999 -> 1000
GOL00000 -> 1000
XYZ12347 -> 1000
```

