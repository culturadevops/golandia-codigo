# SALIDA-extra — 2026-12-09T02:35Z

## 1. GoReSym contra Go 1.27
```
$ GoReSym -about 2>&1 | grep -i version; for b in tienda-normal tienda-sw-trimpath tienda-garble tienda-garble-max; do printf '%s: ' $b; GoReSym -t -d -p /banco/bin/$b 2>/dev/null; echo; done
Version: v3.4.1
tienda-normal: {"error": "Failed to parse file: no valid pclntab found"}

tienda-sw-trimpath: {"error": "Failed to parse file: no valid pclntab found"}

tienda-garble: DEBUG: validateAndConvertModuleData_116 minpc validation failed: be2000000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: be2000000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: be2000000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: be2000000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: be2000000000 != 401000
{"error": "Failed to parse file: no valid pclntab found"}

tienda-garble-max: DEBUG: validateAndConvertModuleData_116 minpc validation failed: 1dc2800000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: 1dc2800000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: 1dc2800000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: 1dc2800000000 != 401000
DEBUG: validateAndConvertModuleData_116 minpc validation failed: 1dc2800000000 != 401000
{"error": "Failed to parse file: no valid pclntab found"}

```

## 2. Rizin: de la cadena X-Clave al código que la usa (tienda-normal)
```
$ rizin -q -e scr.color=0 -c '/zq X-Clave' /banco/bin/tienda-normal 2>/dev/null
0x00692833
```

```
$ rizin -q -e scr.color=0 -c 'aa; aar; axt @ 0x00692833' /banco/bin/tienda-normal 2>/dev/null
sym.main.manejarAdmin 0x628f80 [DATA] lea rbx, qword [0x00692833]
```

## 3. redress con garble
```
$ redress packages /banco/bin/tienda-garble | head -5; redress info /banco/bin/tienda-garble-max | head -5
Packages:
Name  Version
----  -------

OS        EM_X86_64
Arch      amd64
# main    0
# std     0
# vendor  0
```

## 4. La regla del cupón en ensamblador (REA + Rizin), donde Ghidra no desensambló: tienda-sw-trimpath
```
$ rea execute-rizin-command /banco/bin/tienda-sw-trimpath 'af @ 0x628d00; pdf @ 0x628d00' --json | jq -r .normalized_result.stdout | grep -E 'cmp|imul' | grep -E '0x8$|0x4f47|0x4c|0x9$|0x11|0x55|0x64' | sed -E 's/ +/ /g' | cut -c1-90
| |||: 0x00628d7c cmp word [rax], 0x4f47 ; 'GO'
| ||||: 0x00628d83 cmp byte [rax+0x02], 0x4c ; 'L'
| `-----> 0x00628e29 cmp rcx, 0x11 ; 17
| ||: 0x00628e39 imul rcx, rcx, 0x55
```

## 5. Nombres que deja garble (tienda-garble)
```
$ strings /banco/bin/tienda-garble | grep -E '^main\.[A-Za-z0-9_]+$' | head -6
main.b3HwnNnonAHa
main.cnSlfl0wDIL
main.aps4_va6K
main.main
main.wp282SDN
main.iBMkfS8J
```

## 6. Ejecutar el más ofuscado y mirar su memoria (corrige §4 de SALIDA.md: allí se volcó también la memoria del bash que lo lanzó, que contiene el propio patrón)
```
$ cd /banco/bin; ./tienda-garble-max >/tmp/log 2>&1 & P=$!; sleep 1; curl -s -H 'X-Clave: adivina' localhost:8080/admin; gcore -o /tmp/core $P >/dev/null 2>&1; ls /tmp/core.*; strings /tmp/core.$P | grep -o -E 'gl_demo_NO_ES_REAL[A-Za-z0-9_]*|https://pagos[a-z./0-9]*' | sort | uniq -c; kill $P
prohibido
/tmp/core.217
      2 gl_demo_NO_ES_REAL_7f3a9c2e51
      2 https://pagos.interno.golandia.test/v1/cobrar
```

