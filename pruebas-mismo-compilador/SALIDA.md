# SALIDA — Mismo compilador, dos resultados (golandia 1011)

> Corrida del 2026-11-29 16:25 con el candado `_logs/banco.lock` tomado y sin `fab.py producir` vivo. Imagen `gl-cmp-banco:1` (Dockerfile de esta carpeta: gcc:16.2.0 + clang de Debian 13 + golang:1.27.4). `docker run --rm --cpuset-cpus=2 --ulimit core=1`: un solo núcleo. Docker 29.6.2. Regenerable con `ejecutar.sh`.

## 0 · Versiones
```
$ gcc --version | head -1
gcc (GCC) 16.2.0
$ g++ --version | head -1
g++ (GCC) 16.2.0
$ gccgo --version | head -1
gccgo (GCC) 16.2.0
$ clang --version | head -1
Debian clang version 19.1.7 (3+b1)
$ go version
go version go1.27.4 linux/amd64
$ uname -m
x86_64
```

## 1 · gcc y g++: el mismo GCC, distinto frontend
```
$ ls -l /usr/local/bin/gcc /usr/local/bin/g++ /usr/local/bin/gccgo
-rwxr-xr-x 2463968 /usr/local/bin/g++
-rwxr-xr-x 2459872 /usr/local/bin/gcc
-rwxr-xr-x 2459872 /usr/local/bin/gccgo
$ gcc -print-prog-name=cc1
/usr/local/libexec/gcc/x86_64-linux-gnu/16.2.0/cc1
$ g++ -print-prog-name=cc1plus
/usr/local/libexec/gcc/x86_64-linux-gnu/16.2.0/cc1plus
$ gccgo -print-prog-name=go1
/usr/local/libexec/gcc/x86_64-linux-gnu/16.2.0/go1
$ gcc -### -c suma.c             (qué compilador llama)
cc1
$ g++ -### -x c++ -c suma.c      (qué compilador llama)
cc1plus
```

## 2 · El mismo suma.c, como C y como C++ (-O2)
```
$ nm suma_c.o
0000000000000000 T suma
$ nm suma_cpp.o
0000000000000000 T _Z4sumaPKii
$ c++filt _Z4sumaPKii
suma(int const*, int)
$ instrucciones en suma_c.o:   14
$ instrucciones en suma_cpp.o: 14
$ diff de las instrucciones (sin direcciones)
2c2
< jle    20 <suma+0x20>
---
> jle    20 <_Z4sumaPKii+0x20>
11c11
< jne    10 <suma+0x10>
---
> jne    10 <_Z4sumaPKii+0x10>
```

## 3 · El mismo bucle.c con opciones distintas (mediana de 5)
```
$ ./bucle_gcc_O0
resultado 25998900000  tiempo 2128 ms
$ ./bucle_gcc_O2
resultado 25998900000  tiempo 398 ms
$ ./bucle_clang_O2
resultado 25998900000  tiempo 154 ms
```
| binario | mediana | las 5 corridas |
|---|---|---|
| gcc_O0 | 2232 ms | 2232 2214 2210 2271 2291 |
| gcc_O1 | 401 ms | 403 400 401 401 404 |
| gcc_O2 | 400 ms | 397 405 399 400 401 |
| gcc_O3 | 197 ms | 195 198 196 197 198 |
| clang_O0 | 936 ms | 935 937 933 939 936 |
| clang_O2 | 155 ms | 154 157 157 155 155 |

| binario | bytes |
|---|---|
| gcc_O0 | 15800 |
| gcc_O2 | 15800 |
| gcc_O3 | 15848 |
| clang_O2 | 16112 |

## 4 · El ensamblador de la función suma (objdump -d -M intel)

### gcc_O0 — 22 instrucciones
```
push rbp
mov rbp,rsp
mov QWORD PTR [rbp-0x18],rdi
mov DWORD PTR [rbp-0x1c],esi
mov QWORD PTR [rbp-0x8],0x0
mov DWORD PTR [rbp-0xc],0x0
jmp 401172 <suma+0x3c>
mov eax,DWORD PTR [rbp-0xc]
cdqe
lea rdx,[rax*4+0x0]
mov rax,QWORD PTR [rbp-0x18]
add rax,rdx
mov eax,DWORD PTR [rax]
cdqe
add QWORD PTR [rbp-0x8],rax
add DWORD PTR [rbp-0xc],0x1
mov eax,DWORD PTR [rbp-0xc]
cmp eax,DWORD PTR [rbp-0x1c]
jl 401152 <suma+0x1c>
mov rax,QWORD PTR [rbp-0x8]
pop rbp
ret
```

### gcc_O2 — 14 instrucciones
```
test esi,esi
jle 4012f0 <suma+0x20>
mov esi,esi
xor eax,eax
lea rcx,[rdi+rsi*4]
nop DWORD PTR [rax+0x0]
movsxd rdx,DWORD PTR [rdi]
add rdi,0x4
add rax,rdx
cmp rdi,rcx
jne 4012e0 <suma+0x10>
ret
xor eax,eax
ret
```

### gcc_O3 — 53 instrucciones
```
test esi,esi
jle 401438 <suma+0xb8>
lea eax,[rsi-0x1]
cmp eax,0x2
jbe 40143b <suma+0xbb>
mov ecx,esi
mov rax,rdi
pxor xmm1,xmm1
shr ecx,0x2
mov edx,ecx
shl rdx,0x4
add rdx,rdi
data16 cs nop WORD PTR [rax+rax*1+0x0]
data16 cs nop WORD PTR [rax+rax*1+0x0]
nop
movdqu xmm0,XMMWORD PTR [rax]
add rax,0x10
movdqa xmm2,xmm0
movdqa xmm3,xmm0
psrad xmm2,0x1f
punpckldq xmm3,xmm2
punpckhdq xmm0,xmm2
paddq xmm1,xmm3
paddq xmm1,xmm0
cmp rax,rdx
jne 4013c0 <suma+0x40>
movdqa xmm0,xmm1
lea edx,[rcx*4+0x0]
psrldq xmm0,0x8
paddq xmm1,xmm0
movq rax,xmm1
cmp esi,edx
je 40143a <suma+0xba>
mov ecx,edx
movsxd r8,DWORD PTR [rdi+rcx*4]
add rax,r8
lea r8d,[rdx+0x1]
cmp esi,r8d
jle 40143a <suma+0xba>
movsxd r8,DWORD PTR [rdi+rcx*4+0x4]
add edx,0x2
add rax,r8
cmp esi,edx
jle 40143a <suma+0xba>
movsxd rdx,DWORD PTR [rdi+rcx*4+0x8]
add rax,rdx
ret
nop DWORD PTR [rax+0x0]
xor eax,eax
ret
xor edx,edx
xor eax,eax
jmp 401407 <suma+0x87>
```

### clang_O2 — 46 instrucciones
```
test esi,esi
jle 1161 <suma+0x11>
mov ecx,esi
cmp esi,0x3
ja 1164 <suma+0x14>
xor edx,edx
xor eax,eax
jmp 11e0 <suma+0x90>
xor eax,eax
ret
mov edx,ecx
and edx,0x7ffffffc
mov eax,ecx
shr eax,0x2
and eax,0x1fffffff
shl rax,0x4
pxor xmm0,xmm0
xor esi,esi
pxor xmm1,xmm1
data16 data16 cs nop WORD PTR [rax+rax*1+0x0]
movq xmm2,QWORD PTR [rdi+rsi*1]
movq xmm3,QWORD PTR [rdi+rsi*1+0x8]
pxor xmm4,xmm4
pcmpgtd xmm4,xmm2
punpckldq xmm2,xmm4
paddq xmm0,xmm2
pxor xmm2,xmm2
pcmpgtd xmm2,xmm3
punpckldq xmm3,xmm2
paddq xmm1,xmm3
add rsi,0x10
cmp rax,rsi
jne 1190 <suma+0x40>
paddq xmm1,xmm0
pshufd xmm0,xmm1,0xee
paddq xmm0,xmm1
movq rax,xmm0
cmp edx,ecx
je 11ef <suma+0x9f>
nop WORD PTR [rax+rax*1+0x0]
movsxd rsi,DWORD PTR [rdi+rdx*4]
add rax,rsi
inc rdx
cmp rcx,rdx
jne 11e0 <suma+0x90>
ret
```

## 5 · El mismo algoritmo: ordenar 5 millones de enteros (mediana de 5)
```
$ ./ordenar_c
C qsort         v[0]=155 v[mitad]=1073991523 v[fin]=2147483264  tiempo 497 ms
$ ./ordenar_cpp_qsort
C++ con qsort   v[0]=155 v[mitad]=1073991523 v[fin]=2147483264  tiempo 497 ms
$ ./ordenar_cpp
C++ std::sort   v[0]=155 v[mitad]=1073991523 v[fin]=2147483264  tiempo 284 ms
$ ./ordenar_go
Go slices.Sort  v[0]=155 v[mitad]=1073991523 v[fin]=2147483264  tiempo 314 ms
```
| programa | mediana | las 5 corridas |
|---|---|---|
| C, gcc -O2, qsort | 492 ms | 489 491 497 492 492 |
| C++, g++ -O2, qsort | 493 ms | 494 488 494 490 493 |
| C++, g++ -O2, std::sort | 274 ms | 273 274 272 276 276 |
| C++, g++ -O0, std::sort | 529 ms | 529 526 531 531 527 |
| Go 1.27, slices.Sort | 314 ms | 314 317 311 317 313 |

## 6 · Escribir 2 millones de líneas a /dev/null (g++ -O2, mediana de 5)
| modo | mediana | las 5 corridas |
|---|---|---|
| printf | 42 ms | 42 42 41 43 45 |
| endl | 203 ms | 210 203 202 203 204 |
| salto | 39 ms | 39 38 40 40 39 |

```
$ strace -c -e trace=write ./escribir printf   → llamadas a write: 6566
$ strace -c -e trace=write ./escribir endl   → llamadas a write: 2000001
$ strace -c -e trace=write ./escribir salto   → llamadas a write: 2
```

## 7 · Excepciones contra código de error (g++ -O2)
```
$ ./excepciones
sin fallar, misma funcion          1.3 ms
fallando, codigo de error          0.6 ms
fallando, excepcion lanzada      444.5 ms
fallos contados: 2000000 (res=1783293664)
```
Otras corridas (solo la línea de la excepción):
- fallando, excepcion lanzada      448.1 ms
- fallando, excepcion lanzada      441.2 ms
- fallando, excepcion lanzada      444.9 ms
- fallando, excepcion lanzada      447.8 ms

## 8 · hola mundo: lo que arrastra cada uno
| binario | bytes |
|---|---|
| hola_c | 15688 |
| hola_cpp | 15880 |
| hola_c_static | 937144 |
| hola_cpp_static | 2497656 |
| hola_go | 2342169 |
```
$ ldd hola_c
linux-vdso.so.1
libc.so.6
/lib64/ld-linux-x86-64.so.2
$ ldd hola_cpp
linux-vdso.so.1
libstdc++.so.6
libm.so.6
libgcc_s.so.1
libc.so.6
/lib64/ld-linux-x86-64.so.2
$ ldd hola_go
not a dynamic executable
```

## 9 · Go: el mismo bucle con el compilador oficial y con gccgo (mediana de 5)
```
$ ./bucle_go
resultado 25998900000  tiempo 402 ms
$ ./bucle_gccgo_O2
resultado 25998900000  tiempo 148 ms
```
| binario | mediana | las 5 corridas |
|---|---|---|
| go build (gc) | 403 ms | 401 403 403 405 393 |
| go build -gcflags='-N -l' | 2370 ms | 2455 2401 2370 2225 2184 |
| gccgo -O0 | 2154 ms | 2179 2295 2154 2140 2117 |
| gccgo -O2 | 153 ms | 155 154 153 150 150 |

| binario | bytes |
|---|---|
| bucle_go | 2366884 |
| bucle_go_sinopt | 2370610 |
| bucle_gccgo_O2 | 125360 |
```
$ ldd bucle_gccgo_O2
linux-vdso.so.1
libgo.so.25
libm.so.6
libgcc_s.so.1
libc.so.6
/lib64/ld-linux-x86-64.so.2
```

## 10 · Go: lo que decide el compilador (-gcflags=-m) y su ensamblador
```
$ go build -gcflags=-m inline.go
# command-line-arguments
./inline.go:4:6: can inline doble
./inline.go:6:6: can inline main
./inline.go:8:14: inlining call to doble
./inline.go:7:11: make([]int, 3) does not escape
```

### go build — 12 instrucciones de main.suma
```
MOVQ AX, 0x8(SP)
XORL CX, CX
XORL DX, DX
JMP 0x49bbd8
LEAQ 0(AX)(DX*4), SI
MOVSXD 0(SI), SI
ADDQ SI, CX
INCQ DX
CMPQ BX, DX
JG 0x49bbcb
MOVQ CX, AX
RET
```

### go build -gcflags='-N -l' — 33 instrucciones de main.suma

### gccgo -O2 — símbolo: main.suma.constprop.0.isra.0 — 35 instrucciones
```
$ nm bucle_gccgo_O2 | grep main.suma
0000000000403ab0 t main.suma.constprop.0.isra.0
cmp rsp,QWORD PTR fs:0x70
jb 403b4b <main.suma.constprop.0.isra.0+0x9b>
pxor xmm2,xmm2
xor eax,eax
data16 cs nop WORD PTR [rax+rax*1+0x0]
data16 cs nop WORD PTR [rax+rax*1+0x0]
data16 cs nop WORD PTR [rax+rax*1+0x0]
data16 cs nop WORD PTR [rax+rax*1+0x0]
data16 cs nop WORD PTR [rax+rax*1+0x0]
nop DWORD PTR [rax+0x0]
mov rdx,rax
shl rdx,0x4
movdqu xmm0,XMMWORD PTR [rdi+rdx*1]
mov edx,DWORD PTR [rdi+rax*4]
add rax,0x1
movdqa xmm1,xmm0
movdqa xmm3,xmm0
psrad xmm1,0x1f
punpckldq xmm3,xmm1
punpckhdq xmm0,xmm1
paddq xmm0,xmm3
paddq xmm2,xmm0
cmp rax,0x9c4
jne 403b00 <main.suma.constprop.0.isra.0+0x50>
movdqa xmm0,xmm2
psrldq xmm0,0x8
paddq xmm2,xmm0
movq rax,xmm2
ret
xor r10d,r10d
xor r11d,r11d
call 403e02 <__morestack>
ret
jmp 403abf <main.suma.constprop.0.isra.0+0xf>
nop DWORD PTR [rax+0x0]
```

## 11 · gccgo y el Go de hoy
```
$ /usr/local/bin/go version     (el go que trae gccgo)
go version go1.18 gccgo (GCC) 16.2.0 linux/amd64
$ gccgo -O2 -o nuevo nuevo.go
nuevo.go:6:15: error: import file 'slices' not found
nuevo.go:10:13: error: invalid type for range clause
nuevo.go:11:32: error: reference to undefined name 'min'
nuevo.go:13:21: error: reference to undefined name 'slices'
nuevo.go:10:9: error: range clause must have array, slice, string, map, or channel type
$ go build -o nuevo nuevo.go && ./nuevo   (el oficial)
0 0
1 1
2 1
5
```
