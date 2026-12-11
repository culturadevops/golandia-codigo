# SALIDA-demos — lo que no es cronómetro (golandia 1091)

> 2026-12-09 11:13. Regenerable con `python investigacion/demos_pyl.py`. Comandos ejecutados tal cual.


## Versiones

```
$ docker run --rm --name gl-pyl-demo gl-pyl-pydemos:1 python -VV
Python 3.15.3 (main, Dec  8 2026, 22:14:25) [GCC 14.2.0]
```
(rc=0)

```
$ docker run --rm --name gl-pyl-demo gl-pyl-pydemos-jit:1 python3 -c "import sys; print(sys.version); print('JIT disponible:', sys._jit.is_available(), '· activo:', sys._jit.is_enabled())"
3.15.3 (main, Dec  9 2026, 16:07:02) [GCC 14.2.0]
JIT disponible: True · activo: False
```
(rc=0)

```
$ docker run --rm --name gl-pyl-demo -e PYTHON_JIT=1 gl-pyl-pydemos-jit:1 python3 -c "import sys; print('PYTHON_JIT=1 → JIT activo:', sys._jit.is_enabled())"
PYTHON_JIT=1 → JIT activo: True
```
(rc=0)

```
$ docker run --rm --name gl-pyl-demo gl-pyl-pydemos-ft:1 python3 -c "import sys; print(sys.version); print('GIL activo:', sys._is_gil_enabled())"
3.15.3 free-threading build (main, Dec  9 2026, 16:12:02) [GCC 14.2.0]
GIL activo: False
```
(rc=0)

```
$ docker run --rm --name gl-pyl-demo --entrypoint go golang:1.27.5-trixie version
go version go1.27.5 linux/amd64
```
(rc=0)


## Bytecode (dis)

```
$ docker run --rm --name gl-pyl-demo gl-pyl-pydemos:1 python dis_demo.py
3.15.3
== dis.dis(suma)
  8           RESUME                   0

  9           LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (a, b)
              BINARY_OP                0 (+)
              RETURN_VALUE
== el mismo + con tipos distintos (se decide al ejecutar)
suma(1, 2) = 3
suma(1.5, 2) = 3.5
suma('go', 'landia') = 'golandia'
suma([1], [2]) = [1, 2]
== dis.dis(trabajo)
  2           RESUME                   0

  3           LOAD_SMALL_INT           0
              STORE_FAST               2 (s)

  4           LOAD_GLOBAL              1 (range + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (desde, hasta)
              CALL                     2
              GET_ITER                 0
      L1:     FOR_ITER                25 (to L2)
              STORE_FAST               3 (i)

  5           LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (s, i)
              LOAD_FAST_BORROW         3 (i)
              BINARY_OP                5 (*)
              LOAD_SMALL_INT           7
              BINARY_OP                6 (%)
              BINARY_OP               13 (+=)
              STORE_FAST               2 (s)
              JUMP_BACKWARD           27 (to L1)

  4   L2:     END_FOR
              POP_ITER

  6           LOAD_FAST_BORROW         2 (s)
              RETURN_VALUE
== dis.dis(trabajo, adaptive=True) tras calentar (el intérprete especializa)
  2           RESUME_CHECK             0

  3           LOAD_SMALL_INT           0
              STORE_FAST               2 (s)

  4           LOAD_GLOBAL_BUILTIN      1 (range + NULL)
              LOAD_FAST_BORROW_LOAD_FAST_BORROW 1 (desde, hasta)
              CALL_BUILTIN_CLASS       2
              GET_ITER                 0
      L1:     FOR_ITER_RANGE          25 (to L2)
              STORE_FAST               3 (i)

  5           LOAD_FAST_BORROW_LOAD_FAST_BORROW 35 (s, i)
              LOAD_FAST_BORROW         3 (i)
              BINARY_OP_MULTIPLY_INT   5 (*)
              LOAD_SMALL_INT           7
              BINARY_OP                6 (%)
              BINARY_OP_ADD_INT       13 (+=)
              STORE_FAST               2 (s)
              JUMP_BACKWARD_NO_JIT    27 (to L1)

  4   L2:     END_FOR
              POP_ITER

  6           LOAD_FAST_BORROW         2 (s)
              RETURN_VALUE
```
(rc=0)


## Tamaños en Python

```
$ docker run --rm --name gl-pyl-demo gl-pyl-pydemos:1 python tamanos.py
3.15.3
sys.getsizeof(1) = 28
sys.getsizeof(1000) = 28
sys.getsizeof(2**62) = 36
sys.getsizeof(2**64) = 36
sys.getsizeof(1.5) = 24
sys.getsizeof(True) = 28
sys.getsizeof('a') = 42
sys.getsizeof([]) = 56
lista de 1000000 int: 40.4 MB (40.4 bytes por número)
array('q') de 1000000: 8.2 MB (8.2 bytes por número)
numpy int64 de 1000000: 8.0 MB (8.0 bytes por número)
```
(rc=0)


## Tamaños en Go

```
$ docker run --rm --name gl-pyl-demo gl-pyl-godemos:1 tamanos
go1.27.5
unsafe.Sizeof(int) = 8
unsafe.Sizeof(float64) = 8
unsafe.Sizeof(bool) = 1
[]int de 1000000: 8.0 MB (8.0 bytes por número)
[]any de 1000000 (cada int en su caja): 24.0 MB (24.0 bytes por número)
```
(rc=0)


## El bucle de Go en ensamblador (go tool objdump -s main.trabajo)

```
$ docker run --rm --name gl-pyl-demo --entrypoint cat gl-pyl-godemos:1 /objdump.txt
TEXT main.trabajo(SB) /src/trabajo.go
  trabajo.go:8		0x523cc0		31c9			XORL CX, CX			
  trabajo.go:8		0x523cc2		eb3c			JMP 0x523d00			
  trabajo.go:9		0x523cc4		4889c2			MOVQ AX, DX			
  trabajo.go:9		0x523cc7		480fafc0		IMULQ AX, AX			
  trabajo.go:9		0x523ccb		4889c6			MOVQ AX, SI			
  trabajo.go:9		0x523cce		48b82549922449922449	MOVQ $0x4924924924924925, AX	
  trabajo.go:8		0x523cd8		4889d7			MOVQ DX, DI			
  trabajo.go:9		0x523cdb		48f7ee			IMULQ SI			
  trabajo.go:9		0x523cde		48d1fa			SARQ $0x1, DX			
  trabajo.go:9		0x523ce1		4989f0			MOVQ SI, R8			
  trabajo.go:9		0x523ce4		48c1fe3f		SARQ $0x3f, SI			
  trabajo.go:9		0x523ce8		4829f2			SUBQ SI, DX			
  trabajo.go:9		0x523ceb		488d3452		LEAQ 0(DX)(DX*2), SI		
  trabajo.go:9		0x523cef		488d1472		LEAQ 0(DX)(SI*2), DX		
  trabajo.go:9		0x523cf3		4929d0			SUBQ DX, R8			
  trabajo.go:9		0x523cf6		4c01c1			ADDQ R8, CX			
  trabajo.go:8		0x523cf9		488d4701		LEAQ 0x1(DI), AX		
  trabajo.go:8		0x523cfd		0f1f00			NOPL 0(AX)			
  trabajo.go:8		0x523d00		4839c3			CMPQ BX, AX			
  trabajo.go:8		0x523d03		7fbf			JG 0x523cc4			
  trabajo.go:11		0x523d05		4889c8			MOVQ CX, AX			
  trabajo.go:11		0x523d08		c3			RET
```
(rc=0)


## Cuánto tarda en importar FastAPI (python -X importtime, total)

```
$ docker run --rm --name gl-pyl-demo --entrypoint sh gl-pyl-py:1 -c "python -X importtime -c 'import fastapi, uvicorn, asyncpg' 2>&1 | tail -3"
import time:       492 |        492 |   asyncpg.pool
import time:        79 |         79 |   asyncpg._version
import time:       149 |       7934 | asyncpg
```
(rc=0)


## Líneas del servidor (sin vacías ni comentarios)

```
$ sh -c "cd py && grep -v -E '^\\s*(#|$)' servidor.py | wc -l; cd ../go/servidor && grep -v -E '^\\s*(//|$)' main.go | wc -l"
30
64
```
(rc=0)
