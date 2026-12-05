# SALIDA — Rust para programadores de Go

> Generado por `ejecutar_todo.py`. **No se escribe a mano.** Los errores de compilación son a propósito:
> cada lección enseña qué dice el compilador. «codigo de salida 101» = cargo no compiló o el programa
> de Rust entró en pánico; «codigo de salida 1» de go run = no compiló o el programa terminó con error.
> Cada lección lleva la fecha en que se ejecutó por última vez.

- última ejecución: `2026-12-04 13:18:01Z`
- `rustc 1.99.1 (58cf8f9c3 2026-10-13)`
- `cargo 1.99.1 (5f94df478 2026-08-27)`
- `go version go1.27.4 linux/amd64`
- `Linux 6.18.33.2-microsoft-standard-WSL2 x86_64`
- `límite de CPU del contenedor (cgroup cpu.max): 400000 100000`

## parte1/01_asignar

`bash parte1/01_asignar/demo.sh` · código de salida `0` · 2026-12-04 12:51:16Z

```
--- a_compartir.go
package main

import "fmt"

func main() {
	a := []string{"Go", "Rust"}
	b := a // copia la cabecera del slice: a y b apuntan al mismo arreglo
	b[0] = "Zig"
	fmt.Println("a:", a)
	fmt.Println("b:", b)
}
---
$ go run main.go
a: [Zig Rust]
b: [Zig Rust]
[codigo de salida: 0]
--- a_mover.rs
fn main() {
    let a = vec![String::from("Go"), String::from("Rust")];
    let b = a; // el vector se MUEVE: ahora el dueño es b
    println!("a: {:?}", a);
    println!("b: {:?}", b);
}
---
$ cargo run
error[E0382]: borrow of moved value: `a`
 --> src/main.rs:4:25
  |
2 |     let a = vec![String::from("Go"), String::from("Rust")];
  |         - move occurs because `a` has type `Vec<String>`, which does not implement the `Copy` trait
3 |     let b = a; // el vector se MUEVE: ahora el dueño es b
  |             - value moved here
4 |     println!("a: {:?}", a);
  |                         ^ value borrowed here after move
  |
help: consider cloning the value if the performance cost is acceptable
  |
3 |     let b = a.clone(); // el vector se MUEVE: ahora el dueño es b
  |              ++++++++

For more information about this error, try `rustc --explain E0382`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_clonar.go
package main

import (
	"fmt"
	"slices"
)

func main() {
	a := []string{"Go", "Rust"}
	b := slices.Clone(a) // copia de verdad
	b[0] = "Zig"
	fmt.Println("a:", a)
	fmt.Println("b:", b)
}
---
$ go run main.go
a: [Go Rust]
b: [Zig Rust]
[codigo de salida: 0]
--- b_clonar.rs
fn main() {
    let a = vec![String::from("Go"), String::from("Rust")];
    let mut b = a.clone(); // copia de verdad, y se escribe
    b[0] = String::from("Zig");
    println!("a: {:?}", a);
    println!("b: {:?}", b);
}
---
$ cargo run
a: ["Go", "Rust"]
b: ["Zig", "Rust"]
[codigo de salida: 0]
--- c_copy.rs
fn main() {
    let n = 42; // un i32 es Copy: asignarlo lo copia, no lo mueve
    let m = n;
    println!("n = {n}, m = {m}");

    let s = String::from("golandia"); // un String no es Copy
    let t = s;
    println!("t = {t}");
}
---
$ cargo run
n = 42, m = 42
t = golandia
[codigo de salida: 0]
```

## parte1/02_funciones

`bash parte1/02_funciones/demo.sh` · código de salida `0` · 2026-12-04 12:51:16Z

```
--- a_pasar.go
package main

import "fmt"

func contar(v []string) int {
	return len(v)
}

func main() {
	lenguajes := []string{"Go", "Rust", "Zig"}
	fmt.Println("hay", contar(lenguajes))
	fmt.Println("sigo usando:", lenguajes)
}
---
$ go run main.go
hay 3
sigo usando: [Go Rust Zig]
[codigo de salida: 0]
--- a_pasar.rs
fn contar(v: Vec<String>) -> usize {
    v.len()
} // aquí se libera el vector: la función era su dueña

fn main() {
    let lenguajes = vec![String::from("Go"), String::from("Rust"), String::from("Zig")];
    println!("hay {}", contar(lenguajes));
    println!("sigo usando: {:?}", lenguajes);
}
---
$ cargo run
error[E0382]: borrow of moved value: `lenguajes`
 --> src/main.rs:8:35
  |
6 |     let lenguajes = vec![String::from("Go"), String::from("Rust"), String::from("Zig")];
  |         --------- move occurs because `lenguajes` has type `Vec<String>`, which does not implement the `Copy` trait
7 |     println!("hay {}", contar(lenguajes));
  |                               --------- value moved here
8 |     println!("sigo usando: {:?}", lenguajes);
  |                                   ^^^^^^^^^ value borrowed here after move
  |
note: consider changing this parameter type in function `contar` to borrow instead if owning the value isn't necessary
 --> src/main.rs:1:14
  |
1 | fn contar(v: Vec<String>) -> usize {
  |    ------    ^^^^^^^^^^^ this parameter takes ownership of the value
  |    |
  |    in this function
help: consider cloning the value if the performance cost is acceptable
  |
7 |     println!("hay {}", contar(lenguajes.clone()));
  |                                        ++++++++

For more information about this error, try `rustc --explain E0382`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_devolver.rs
// Arreglo 1: la función devuelve lo que recibió (devuelve la propiedad).
fn contar(v: Vec<String>) -> (usize, Vec<String>) {
    (v.len(), v)
}

// Arreglo 2: la función solo lo pide prestado (&). Es lo normal; lo vemos en la parte 2.
fn contar_prestado(v: &Vec<String>) -> usize {
    v.len()
}

fn main() {
    let lenguajes = vec![String::from("Go"), String::from("Rust"), String::from("Zig")];
    let (n, lenguajes) = contar(lenguajes);
    println!("hay {n}");
    println!("hay {}", contar_prestado(&lenguajes));
    println!("sigo usando: {:?}", lenguajes);
}
---
$ cargo run
hay 3
hay 3
sigo usando: ["Go", "Rust", "Zig"]
[codigo de salida: 0]
```

## parte1/03_liberar

`bash parte1/03_liberar/demo.sh` · código de salida `0` · 2026-12-04 12:51:46Z

```
--- a_cuando.go
package main

import (
	"fmt"
	"runtime"
	"time"
)

type Recurso struct{ nombre string }

func nuevo(nombre string) *Recurso {
	r := &Recurso{nombre}
	// Go 1.24+: la función corre cuando el recolector decide que r ya no se usa.
	runtime.AddCleanup(r, func(n string) { fmt.Println("libero", n) }, nombre)
	return r
}

func main() {
	a := nuevo("a")
	{
		b := nuevo("b")
		_ = b
		fmt.Println("fin del bloque interno")
	}
	time.Sleep(50 * time.Millisecond)
	fmt.Println("fin de main")
	runtime.KeepAlive(a)
}
---
$ go run main.go
fin del bloque interno
fin de main
[codigo de salida: 0]
--- b_forzar.go
package main

import (
	"fmt"
	"runtime"
	"time"
)

type Recurso struct{ nombre string }

func nuevo(nombre string) *Recurso {
	r := &Recurso{nombre}
	runtime.AddCleanup(r, func(n string) { fmt.Println("libero", n) }, nombre)
	return r
}

func main() {
	a := nuevo("a")
	{
		b := nuevo("b")
		_ = b
		fmt.Println("fin del bloque interno")
	}
	runtime.GC() // le pido al recolector que pase YA
	time.Sleep(50 * time.Millisecond)
	fmt.Println("fin de main")
	runtime.KeepAlive(a)
}
---
$ go run main.go
fin del bloque interno
libero b
fin de main
[codigo de salida: 0]
--- a_cuando.rs
struct Recurso {
    nombre: &'static str,
}

impl Drop for Recurso {
    fn drop(&mut self) {
        println!("libero {}", self.nombre);
    }
}

fn main() {
    let _a = Recurso { nombre: "a" };
    {
        let _b = Recurso { nombre: "b" };
        println!("fin del bloque interno");
    } // _b sale de su bloque: se libera aquí, siempre
    let c = Recurso { nombre: "c" };
    drop(c); // o antes, si lo pido
    println!("fin de main");
} // _a se libera aquí
---
$ cargo run
fin del bloque interno
libero b
libero c
fin de main
libero a
[codigo de salida: 0]
--- c_compartir.rs
use std::rc::Rc;

struct Recurso {
    nombre: &'static str,
}

impl Drop for Recurso {
    fn drop(&mut self) {
        println!("libero {}", self.nombre);
    }
}

// Si de verdad quieres varios dueños, como en Go: Rc cuenta las referencias.
fn main() {
    let a = Rc::new(Recurso { nombre: "compartido" });
    println!("dueños: {}", Rc::strong_count(&a));
    {
        let b = Rc::clone(&a);
        println!("dueños: {} ({} y {})", Rc::strong_count(&a), a.nombre, b.nombre);
    } // b se va: queda un dueño, todavía no se libera
    println!("dueños: {}", Rc::strong_count(&a));
    drop(a); // el último dueño: ahora sí
    println!("fin de main");
}
---
$ cargo run
dueños: 1
dueños: 2 (compartido y compartido)
dueños: 1
libero compartido
fin de main
[codigo de salida: 0]
```

## parte1/04_defer_drop

`bash parte1/04_defer_drop/demo.sh` · código de salida `0` · 2026-12-04 12:51:16Z

```
--- a_bucle.go
package main

import (
	"fmt"
	"os"
)

func abiertos() int {
	fds, _ := os.ReadDir("/proc/self/fd")
	return len(fds)
}

func main() {
	fmt.Println("al empezar:", abiertos(), "archivos abiertos")
	for i := 1; i <= 3; i++ {
		f, err := os.Open("/etc/hostname")
		if err != nil {
			panic(err)
		}
		defer f.Close() // se cierra al salir de main, no de la vuelta
		fmt.Printf("vuelta %d: %d archivos abiertos\n", i, abiertos())
	}
}
---
$ go run main.go
al empezar: 5 archivos abiertos
vuelta 1: 8 archivos abiertos
vuelta 2: 9 archivos abiertos
vuelta 3: 10 archivos abiertos
[codigo de salida: 0]
--- a_bucle.rs
use std::fs::{self, File};

fn abiertos() -> usize {
    fs::read_dir("/proc/self/fd").unwrap().count()
}

fn main() {
    println!("al empezar: {} archivos abiertos", abiertos());
    for i in 1..=3 {
        let _f = File::open("/etc/hostname").unwrap();
        println!("vuelta {i}: {} archivos abiertos", abiertos());
    } // _f se cierra aquí, al final de CADA vuelta: no hay defer
}
---
$ cargo run
al empezar: 4 archivos abiertos
vuelta 1: 5 archivos abiertos
vuelta 2: 5 archivos abiertos
vuelta 3: 5 archivos abiertos
[codigo de salida: 0]
--- b_funcion.go
package main

import (
	"fmt"
	"os"
)

func abiertos() int {
	fds, _ := os.ReadDir("/proc/self/fd")
	return len(fds)
}

// El arreglo de siempre en Go: una función por vuelta, para que el defer corra en cada una.
func leer(i int) {
	f, err := os.Open("/etc/hostname")
	if err != nil {
		panic(err)
	}
	defer f.Close()
	fmt.Printf("vuelta %d: %d archivos abiertos\n", i, abiertos())
}

func main() {
	fmt.Println("al empezar:", abiertos(), "archivos abiertos")
	for i := 1; i <= 3; i++ {
		leer(i)
	}
}
---
$ go run main.go
al empezar: 5 archivos abiertos
vuelta 1: 8 archivos abiertos
vuelta 2: 8 archivos abiertos
vuelta 3: 8 archivos abiertos
[codigo de salida: 0]
```

## parte1/05_trabajo_del_gc

`bash parte1/05_trabajo_del_gc/demo.sh` · código de salida `0` · 2026-12-04 12:51:16Z

```
--- trabajo.go
package main

import (
	"fmt"
	"runtime"
	"strconv"
)

func main() {
	total := 0
	for ronda := 1; ronda <= 50; ronda++ {
		palabras := make([]string, 0, 200_000)
		for i := 0; i < 200_000; i++ {
			palabras = append(palabras, strconv.Itoa(i*ronda))
		}
		for _, p := range palabras {
			total += len(p)
		}
	} // cada ronda deja 200.000 textos de basura: los recoge el recolector
	var m runtime.MemStats
	runtime.ReadMemStats(&m)
	fmt.Println("bytes de texto:", total)
	fmt.Println("ciclos del recolector:", m.NumGC)
}
---
--- trabajo.rs
fn main() {
    let mut total = 0;
    for ronda in 1..=50 {
        let mut palabras: Vec<String> = Vec::with_capacity(200_000);
        for i in 0..200_000 {
            palabras.push((i * ronda).to_string());
        }
        for p in &palabras {
            total += p.len();
        }
    } // palabras sale de su bloque: sus 200.000 textos se liberan aquí, en cada ronda
    println!("bytes de texto: {total}");
}
---
$ go build -o trabajo-go .
$ cargo build --release
# corrida 1
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-go
bytes de texto: 66284085
ciclos del recolector: 50
0.12 s · 14088 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-rs
bytes de texto: 66284085
0.27 s · 12920 KB de memoria máxima
# corrida 2
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-go
bytes de texto: 66284085
ciclos del recolector: 50
0.11 s · 12800 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-rs
bytes de texto: 66284085
0.27 s · 12804 KB de memoria máxima
# Go con un solo hilo: el recolector ya no tiene otro núcleo donde trabajar
$ GOMAXPROCS=1 /usr/bin/time -f "%e s · %M KB de memoria máxima" ./trabajo-go
bytes de texto: 66284085
ciclos del recolector: 49
0.15 s · 16584 KB de memoria máxima
```
## parte2/01_prestar

`bash parte2/01_prestar/demo.sh` · código de salida `0` · 2026-12-04 12:54:56Z

```
--- a_prestar.go
package main

import "fmt"

func total(v []int) int { // lee
	s := 0
	for _, x := range v {
		s += x
	}
	return s
}

func duplicar(v []int) { // escribe: el slice comparte el arreglo
	for i := range v {
		v[i] *= 2
	}
}

func agregar(v *[]int, x int) { // append puede cambiar el arreglo: hace falta el puntero
	*v = append(*v, x)
}

func main() {
	v := []int{1, 2, 3}
	duplicar(v)
	agregar(&v, 10)
	fmt.Println(v, "total:", total(v))
}
---
$ go run main.go
[2 4 6 10] total: 22
[codigo de salida: 0]
--- a_prestar.rs
fn total(v: &[i32]) -> i32 { // & : prestado para leer
    v.iter().sum()
}

fn duplicar(v: &mut [i32]) { // &mut : prestado para escribir
    for x in v.iter_mut() {
        *x *= 2;
    }
}

fn agregar(v: &mut Vec<i32>, x: i32) {
    v.push(x);
}

fn main() {
    let mut v = vec![1, 2, 3];
    duplicar(&mut v);
    agregar(&mut v, 10);
    println!("{:?} total: {}", v, total(&v));
}
---
$ cargo run
[2, 4, 6, 10] total: 22
[codigo de salida: 0]
--- b_sin_mut.rs
fn duplicar(v: &mut [i32]) {
    for x in v.iter_mut() {
        *x *= 2;
    }
}

fn main() {
    let v = vec![1, 2, 3]; // sin mut
    duplicar(&mut v);
    println!("{:?}", v);
}
---
$ cargo run
error[E0596]: cannot borrow `v` as mutable, as it is not declared as mutable
 --> src/main.rs:9:14
  |
9 |     duplicar(&mut v);
  |              ^^^^^^ cannot borrow as mutable
  |
help: consider changing this to be mutable
  |
8 |     let mut v = vec![1, 2, 3]; // sin mut
  |         +++

For more information about this error, try `rustc --explain E0596`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```

## parte2/02_una_mutable

`bash parte2/02_una_mutable/demo.sh` · código de salida `0` · 2026-12-04 12:54:56Z

```
--- a_puntero_viejo.go
package main

import "fmt"

func main() {
	v := make([]int, 3, 3) // capacidad justa
	v[0] = 1
	p := &v[0]       // un puntero al primer elemento
	v = append(v, 4) // no cabe: append copia todo a un arreglo nuevo
	*p = 100         // escribe en el arreglo VIEJO
	fmt.Println("v[0] =", v[0], " *p =", *p)
}
---
$ go run main.go
v[0] = 1  *p = 100
[codigo de salida: 0]
--- a_puntero_viejo.rs
fn main() {
    let mut v = vec![1, 0, 0];
    let p = &mut v[0]; // una referencia al primer elemento
    v.push(4); // push puede mover el vector a otra parte de la memoria
    *p = 100;
    println!("v[0] = {}", v[0]);
}
---
$ cargo run
error[E0499]: cannot borrow `v` as mutable more than once at a time
 --> src/main.rs:4:5
  |
3 |     let p = &mut v[0]; // una referencia al primer elemento
  |                  - first mutable borrow occurs here
4 |     v.push(4); // push puede mover el vector a otra parte de la memoria
  |     ^ second mutable borrow occurs here
5 |     *p = 100;
  |     -------- first borrow later used here

For more information about this error, try `rustc --explain E0499`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_dos_lectores.rs
fn main() {
    let mut v = vec![1, 0, 0];
    let a = &v; // muchas referencias de lectura: sin problema
    let b = &v;
    println!("{} {}", a[0], b[0]);
    // a y b ya no se usan más abajo: el préstamo terminó aquí
    let p = &mut v[0];
    *p = 100;
    v.push(4);
    println!("{:?}", v);
}
---
$ cargo run
1 1
[100, 0, 0, 4]
[codigo de salida: 0]
```

## parte2/03_carrera

`bash parte2/03_carrera/demo.sh` · código de salida `0` · 2026-12-04 12:54:56Z

```
--- a_contador.go
package main

import (
	"fmt"
	"sync"
)

func main() {
	contador := 0
	var wg sync.WaitGroup
	for range 8 {
		wg.Go(func() {
			for range 100_000 {
				contador++ // ocho goroutines escriben a la vez
			}
		})
	}
	wg.Wait()
	fmt.Println("esperaba 800000, salió", contador)
}
---
$ go run main.go
esperaba 800000, salió 331158
[codigo de salida: 0]
$ go run main.go
esperaba 800000, salió 350827
[codigo de salida: 0]
$ go run -race main.go
      1 Found 2 data race(s)
      2 WARNING: DATA RACE
      1 esperaba 800000, salió 703522
      1 exit status 66
--- a_contador.rs
use std::thread;

fn main() {
    let mut contador = 0;
    thread::scope(|s| {
        for _ in 0..8 {
            s.spawn(|| {
                for _ in 0..100_000 {
                    contador += 1; // ocho hilos escriben a la vez
                }
            });
        }
    });
    println!("esperaba 800000, salió {contador}");
}
---
$ cargo run
error[E0499]: cannot borrow `contador` as mutable more than once at a time
  --> src/main.rs:7:21
   |
 5 |       thread::scope(|s| {
   |                      - has type `&'1 Scope<'1, '_>`
 6 |           for _ in 0..8 {
 7 |               s.spawn(|| {
   |               -       ^^ `contador` was mutably borrowed here in the previous iteration of the loop
   |  _____________|
   | |
 8 | |                 for _ in 0..100_000 {
 9 | |                     contador += 1; // ocho hilos escriben a la vez
   | |                     -------- borrows occur due to use of `contador` in closure
10 | |                 }
11 | |             });
   | |______________- argument requires that `contador` is borrowed for `'1`
   |
note: requirement that the value outlives `'1` introduced here
  --> /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/std/src/thread/scoped.rs:203:34

For more information about this error, try `rustc --explain E0499`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_atomico.go
package main

import (
	"fmt"
	"sync"
	"sync/atomic"
)

func main() {
	var contador atomic.Int64
	var wg sync.WaitGroup
	for range 8 {
		wg.Go(func() {
			for range 100_000 {
				contador.Add(1)
			}
		})
	}
	wg.Wait()
	fmt.Println("esperaba 800000, salió", contador.Load())
}
---
$ go run main.go
esperaba 800000, salió 800000
[codigo de salida: 0]
--- b_atomico.rs
use std::sync::atomic::{AtomicI64, Ordering};
use std::thread;

fn main() {
    let contador = AtomicI64::new(0);
    thread::scope(|s| {
        for _ in 0..8 {
            s.spawn(|| {
                for _ in 0..100_000 {
                    contador.fetch_add(1, Ordering::Relaxed);
                }
            });
        }
    });
    println!("esperaba 800000, salió {}", contador.load(Ordering::Relaxed));
}
---
$ cargo run
esperaba 800000, salió 800000
[codigo de salida: 0]
```

## parte2/04_devolver_local

`bash parte2/04_devolver_local/demo.sh` · código de salida `0` · 2026-12-04 12:54:56Z

```
--- a_local.go
package main

import "fmt"

type Config struct{ puerto int }

func nueva() *Config {
	c := Config{puerto: 8080} // una variable local...
	return &c                 // ...y devuelvo su dirección
}

func main() {
	c := nueva()
	fmt.Println("puerto", c.puerto)
}
---
$ go run main.go
puerto 8080
[codigo de salida: 0]
$ go build -gcflags=-m . 2>&1 | grep heap
./main.go:8:2: moved to heap: c
./main.go:14:14: "puerto" escapes to heap
./main.go:14:25: c.puerto escapes to heap
--- a_local.rs
struct Config {
    puerto: u16,
}

fn nueva() -> &Config {
    let c = Config { puerto: 8080 };
    &c
}

fn main() {
    let c = nueva();
    println!("puerto {}", c.puerto);
}
---
$ cargo run
error[E0106]: missing lifetime specifier
 --> src/main.rs:5:15
  |
5 | fn nueva() -> &Config {
  |               ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but there is no value for it to be borrowed from
help: consider using the `'static` lifetime, but this is uncommon unless you're returning a borrowed value from a `const` or a `static`
  |
5 | fn nueva() -> &'static Config {
  |                +++++++
help: instead, you are more likely to want to return an owned value
  |
5 - fn nueva() -> &Config {
5 + fn nueva() -> Config {
  |

For more information about this error, try `rustc --explain E0106`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_devolver_valor.rs
struct Config {
    puerto: u16,
}

fn nueva() -> Config { // devuelvo el valor: el que llama es el nuevo dueño
    Config { puerto: 8080 }
}

fn nueva_en_heap() -> Box<Config> { // o en el heap, si es grande: Box es el dueño
    Box::new(Config { puerto: 9090 })
}

fn main() {
    let c = nueva();
    let h = nueva_en_heap();
    println!("puerto {} y {}", c.puerto, h.puerto);
}
---
$ cargo run
puerto 8080 y 9090
[codigo de salida: 0]
```

## parte2/05_lifetimes

`bash parte2/05_lifetimes/demo.sh` · código de salida `0` · 2026-12-04 12:54:56Z

```
--- a_mas_largo.go
package main

import "fmt"

func masLargo(a, b string) string {
	if len(a) >= len(b) {
		return a
	}
	return b
}

func main() {
	a := "gopher"
	var resultado string
	{
		b := "ferris el cangrejo"
		resultado = masLargo(a, b)
	}
	fmt.Println(resultado) // b ya salió de su bloque, pero el recolector lo mantiene vivo
}
---
$ go run main.go
ferris el cangrejo
[codigo de salida: 0]
--- a_sin_lifetime.rs
fn mas_largo(a: &str, b: &str) -> &str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    println!("{}", mas_largo("gopher", "ferris"));
}
---
$ cargo run
error[E0106]: missing lifetime specifier
 --> src/main.rs:1:35
  |
1 | fn mas_largo(a: &str, b: &str) -> &str {
  |                 ----     ----     ^ expected named lifetime parameter
  |
  = help: this function's return type contains a borrowed value, but the signature does not say whether it is borrowed from `a` or `b`
help: consider introducing a named lifetime parameter
  |
1 | fn mas_largo<'a>(a: &'a str, b: &'a str) -> &'a str {
  |             ++++     ++          ++          ++

For more information about this error, try `rustc --explain E0106`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_con_lifetime.rs
// 'a: el resultado vive lo que viva el MÁS CORTO de los dos argumentos.
fn mas_largo<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    println!("{}", mas_largo("gopher", "ferris el cangrejo"));
}
---
$ cargo run
ferris el cangrejo
[codigo de salida: 0]
--- c_colgante.rs
fn mas_largo<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    let a = String::from("gopher");
    let resultado;
    {
        let b = String::from("ferris el cangrejo");
        resultado = mas_largo(&a, &b);
    } // b se libera aquí
    println!("{resultado}");
}
---
$ cargo run
error[E0597]: `b` does not live long enough
  --> src/main.rs:10:35
   |
 9 |         let b = String::from("ferris el cangrejo");
   |             - binding `b` declared here
10 |         resultado = mas_largo(&a, &b);
   |                                   ^^ borrowed value does not live long enough
11 |     } // b se libera aquí
   |     - `b` dropped here while still borrowed
12 |     println!("{resultado}");
   |                --------- borrow later used here

For more information about this error, try `rustc --explain E0597`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- d_arreglo.rs
fn mas_largo<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    let a = String::from("gopher");
    let resultado;
    {
        let b = String::from("ferris el cangrejo");
        resultado = mas_largo(&a, &b).to_string(); // una copia propia: ya no depende de b
    }
    println!("{resultado}");
}
---
$ cargo run
ferris el cangrejo
[codigo de salida: 0]
```

## parte2/06_struct_con_referencia

`bash parte2/06_struct_con_referencia/demo.sh` · código de salida `0` · 2026-12-04 12:54:56Z

```
--- a_campos.go
package main

import (
	"fmt"
	"strings"
)

type Linea struct {
	metodo, ruta string // en Go, subcadenas del texto original: comparten memoria
}

func leer(texto string) []Linea {
	var out []Linea
	for _, l := range strings.Split(texto, "\n") {
		m, r, _ := strings.Cut(l, " ")
		out = append(out, Linea{m, r})
	}
	return out
}

func main() {
	log := "GET /\nPOST /api/productos\nGET /up"
	for _, l := range leer(log) {
		fmt.Printf("%-4s %s\n", l.metodo, l.ruta)
	}
}
---
$ go run main.go
GET  /
POST /api/productos
GET  /up
[codigo de salida: 0]
--- a_sin_lifetime.rs
struct Linea {
    metodo: &str,
    ruta: &str,
}

fn main() {
    let l = Linea { metodo: "GET", ruta: "/" };
    println!("{} {}", l.metodo, l.ruta);
}
---
$ cargo run
error[E0106]: missing lifetime specifier
 --> src/main.rs:2:13
  |
2 |     metodo: &str,
  |             ^ expected named lifetime parameter
  |
help: consider introducing a named lifetime parameter
  |
1 ~ struct Linea<'a> {
2 ~     metodo: &'a str,
  |

error[E0106]: missing lifetime specifier
 --> src/main.rs:3:11
  |
3 |     ruta: &str,
  |           ^ expected named lifetime parameter
  |
help: consider introducing a named lifetime parameter
  |
1 ~ struct Linea<'a> {
2 |     metodo: &str,
3 ~     ruta: &'a str,
  |

For more information about this error, try `rustc --explain E0106`.
error: could not compile `ejemplo` (bin "ejemplo") due to 2 previous errors
[codigo de salida: 101]
--- b_con_lifetime.rs
// Linea<'a> no puede vivir más que el texto del que salen metodo y ruta: no copia nada.
struct Linea<'a> {
    metodo: &'a str,
    ruta: &'a str,
}

fn leer(texto: &str) -> Vec<Linea<'_>> {
    texto
        .lines()
        .map(|l| {
            let (metodo, ruta) = l.split_once(' ').unwrap_or((l, ""));
            Linea { metodo, ruta }
        })
        .collect()
}

fn main() {
    let log = String::from("GET /\nPOST /api/productos\nGET /up");
    let lineas = leer(&log);
    for l in &lineas {
        println!("{:<4} {}", l.metodo, l.ruta);
    }
}
---
$ cargo run
GET  /
POST /api/productos
GET  /up
[codigo de salida: 0]
--- c_soltar_texto.rs
// Linea<'a> no puede vivir más que el texto del que salen metodo y ruta: no copia nada.
struct Linea<'a> {
    metodo: &'a str,
    ruta: &'a str,
}

fn leer(texto: &str) -> Vec<Linea<'_>> {
    texto
        .lines()
        .map(|l| {
            let (metodo, ruta) = l.split_once(' ').unwrap_or((l, ""));
            Linea { metodo, ruta }
        })
        .collect()
}

fn main() {
    let log = String::from("GET /\nPOST /api/productos\nGET /up");
    let lineas = leer(&log);
    for l in &lineas {
        println!("{:<4} {}", l.metodo, l.ruta);
    }
    drop(log); // ¿y si suelto el texto mientras las líneas siguen vivas?
    println!("{}", lineas.len());
}
---
$ cargo run
error[E0505]: cannot move out of `log` because it is borrowed
  --> src/main.rs:23:10
   |
18 |     let log = String::from("GET /\nPOST /api/productos\nGET /up");
   |         --- binding `log` declared here
19 |     let lineas = leer(&log);
   |                       ---- borrow of `log` occurs here
...
23 |     drop(log); // ¿y si suelto el texto mientras las líneas siguen vivas?
   |          ^^^ move out of `log` occurs here
24 |     println!("{}", lineas.len());
   |                    ------ borrow later used here
   |
help: consider cloning the value if the performance cost is acceptable
   |
19 |     let lineas = leer(&log.clone());
   |                           ++++++++

For more information about this error, try `rustc --explain E0505`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```
## parte3/01_valor_y_error

`bash parte3/01_valor_y_error/demo.sh` · código de salida `0` · 2026-12-04 12:58:47Z

```
--- a_convertir.go
package main

import (
	"fmt"
	"strconv"
)

func main() {
	for _, texto := range []string{"42", "cuarenta"} {
		n, err := strconv.Atoi(texto)
		if err != nil {
			fmt.Println("error:", err)
			continue
		}
		fmt.Println("número:", n)
	}
}
---
$ go run main.go
número: 42
error: strconv.Atoi: parsing "cuarenta": invalid syntax
[codigo de salida: 0]
--- a_convertir.rs
fn main() {
    for texto in ["42", "cuarenta"] {
        match texto.parse::<i32>() {
            Ok(n) => println!("número: {n}"),
            Err(e) => println!("error: {e}"),
        }
    }
}
---
$ cargo run
número: 42
error: invalid digit found in string
[codigo de salida: 0]
--- b_usar_sin_mirar.rs
fn main() {
    let n = "42".parse::<i32>();
    println!("el doble: {}", n * 2); // ¿y si no era un número?
}
---
$ cargo run
error[E0369]: cannot multiply `Result<i32, ParseIntError>` by `{integer}`
 --> src/main.rs:3:32
  |
3 |     println!("el doble: {}", n * 2); // ¿y si no era un número?
  |                              - ^ - {integer}
  |                              |
  |                              Result<i32, ParseIntError>
  |
note: `Result<i32, ParseIntError>` does not implement `Mul<{integer}>`
 --> /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/core/src/result.rs:558:0
  |
  = note: `Result<i32, ParseIntError>` is defined in another crate

For more information about this error, try `rustc --explain E0369`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```

## parte3/02_propagar

`bash parte3/02_propagar/demo.sh` · código de salida `0` · 2026-12-04 12:58:47Z

```
--- a_puerto.go
package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

func leerPuerto(ruta string) (int, error) {
	datos, err := os.ReadFile(ruta)
	if err != nil {
		return 0, fmt.Errorf("leyendo %s: %w", ruta, err)
	}
	puerto, err := strconv.Atoi(strings.TrimSpace(string(datos)))
	if err != nil {
		return 0, fmt.Errorf("el puerto de %s: %w", ruta, err)
	}
	return puerto, nil
}

func main() {
	os.WriteFile("bueno.txt", []byte("8080\n"), 0o644)
	os.WriteFile("malo.txt", []byte("ochenta\n"), 0o644)
	for _, ruta := range []string{"bueno.txt", "malo.txt", "no-existe.txt"} {
		puerto, err := leerPuerto(ruta)
		if err != nil {
			fmt.Println("error:", err)
			continue
		}
		fmt.Println("puerto:", puerto)
	}
}
---
$ go run main.go
puerto: 8080
error: el puerto de malo.txt: strconv.Atoi: parsing "ochenta": invalid syntax
error: leyendo no-existe.txt: open no-existe.txt: no such file or directory
[codigo de salida: 0]
--- a_puerto.rs
use std::error::Error;
use std::fs;

// ? hace lo mismo que if err != nil { return err }: si hay error, la función lo devuelve ahí mismo.
fn leer_puerto(ruta: &str) -> Result<u16, Box<dyn Error>> {
    let datos = fs::read_to_string(ruta)?;
    let puerto = datos.trim().parse::<u16>()?;
    Ok(puerto)
}

fn main() {
    fs::write("bueno.txt", "8080\n").unwrap();
    fs::write("malo.txt", "ochenta\n").unwrap();
    for ruta in ["bueno.txt", "malo.txt", "no-existe.txt"] {
        match leer_puerto(ruta) {
            Ok(puerto) => println!("puerto: {puerto}"),
            Err(e) => println!("error: {e}"),
        }
    }
}
---
$ cargo run
puerto: 8080
error: invalid digit found in string
error: No such file or directory (os error 2)
[codigo de salida: 0]
--- b_contexto.rs
use anyhow::{Context, Result};
use std::fs;

// Con anyhow, .with_context() es el fmt.Errorf("...: %w", err) de Go.
fn leer_puerto(ruta: &str) -> Result<u16> {
    let datos = fs::read_to_string(ruta).with_context(|| format!("leyendo {ruta}"))?;
    let puerto = datos
        .trim()
        .parse::<u16>()
        .with_context(|| format!("el puerto de {ruta}"))?;
    Ok(puerto)
}

fn main() -> Result<()> {
    fs::write("bueno.txt", "8080\n")?;
    fs::write("malo.txt", "ochenta\n")?;
    for ruta in ["bueno.txt", "malo.txt"] {
        match leer_puerto(ruta) {
            Ok(puerto) => println!("puerto: {puerto}"),
            Err(e) => println!("error: {e:#}"),
        }
    }
    let puerto = leer_puerto("no-existe.txt")?; // main devuelve el error: código de salida 1
    println!("nunca llego aquí: {puerto}");
    Ok(())
}
---
$ cargo run
puerto: 8080
error: el puerto de malo.txt: invalid digit found in string
Error: leyendo no-existe.txt

Caused by:
    No such file or directory (os error 2)
[codigo de salida: 1]
```

## parte3/03_que_error_es

`bash parte3/03_que_error_es/demo.sh` · código de salida `0` · 2026-12-04 12:58:47Z

```
--- a_cual.go
package main

import (
	"errors"
	"fmt"
	"io/fs"
	"os"
	"strconv"
	"strings"
)

type ErrFueraDeRango struct{ Puerto int }

func (e *ErrFueraDeRango) Error() string {
	return fmt.Sprintf("el puerto %d está fuera de rango", e.Puerto)
}

func leerPuerto(ruta string) (int, error) {
	datos, err := os.ReadFile(ruta)
	if err != nil {
		return 0, fmt.Errorf("leyendo %s: %w", ruta, err)
	}
	p, err := strconv.Atoi(strings.TrimSpace(string(datos)))
	if err != nil {
		return 0, fmt.Errorf("el puerto de %s: %w", ruta, err)
	}
	if p < 1024 {
		return 0, &ErrFueraDeRango{p}
	}
	return p, nil
}

func main() {
	os.WriteFile("bueno.txt", []byte("8080\n"), 0o644)
	os.WriteFile("bajo.txt", []byte("80\n"), 0o644)
	os.WriteFile("malo.txt", []byte("ochenta\n"), 0o644)
	for _, ruta := range []string{"bueno.txt", "bajo.txt", "malo.txt", "no-existe.txt"} {
		p, err := leerPuerto(ruta)
		var rango *ErrFueraDeRango
		switch {
		case err == nil:
			fmt.Println(ruta, "-> puerto", p)
		case errors.Is(err, fs.ErrNotExist):
			fmt.Println(ruta, "-> no existe: uso el 8080")
		case errors.As(err, &rango):
			fmt.Println(ruta, "-> puerto reservado:", rango.Puerto)
		default:
			fmt.Println(ruta, "-> otro error:", err)
		}
	}
}
---
$ go run main.go
bueno.txt -> puerto 8080
bajo.txt -> puerto reservado: 80
malo.txt -> otro error: el puerto de malo.txt: strconv.Atoi: parsing "ochenta": invalid syntax
no-existe.txt -> no existe: uso el 8080
[codigo de salida: 0]
--- a_cual.rs
use std::{fs, io, num::ParseIntError};
use thiserror::Error;

// Todos los errores posibles, en un enum. thiserror escribe el Display y el source por ti.
#[derive(Debug, Error)]
enum ErrorPuerto {
    #[error("leyendo {0}")]
    Leer(String, #[source] io::Error),
    #[error("el puerto de {0}")]
    NoEsNumero(String, #[source] ParseIntError),
    #[error("el puerto {0} está fuera de rango")]
    FueraDeRango(u16),
}

fn leer_puerto(ruta: &str) -> Result<u16, ErrorPuerto> {
    let datos = fs::read_to_string(ruta).map_err(|e| ErrorPuerto::Leer(ruta.into(), e))?;
    let p: u16 = datos.trim().parse().map_err(|e| ErrorPuerto::NoEsNumero(ruta.into(), e))?;
    if p < 1024 {
        return Err(ErrorPuerto::FueraDeRango(p));
    }
    Ok(p)
}

fn main() {
    fs::write("bueno.txt", "8080\n").unwrap();
    fs::write("bajo.txt", "80\n").unwrap();
    fs::write("malo.txt", "ochenta\n").unwrap();
    for ruta in ["bueno.txt", "bajo.txt", "malo.txt", "no-existe.txt"] {
        match leer_puerto(ruta) {
            Ok(p) => println!("{ruta} -> puerto {p}"),
            Err(ErrorPuerto::Leer(_, e)) if e.kind() == io::ErrorKind::NotFound => {
                println!("{ruta} -> no existe: uso el 8080")
            }
            Err(ErrorPuerto::FueraDeRango(p)) => println!("{ruta} -> puerto reservado: {p}"),
            Err(e) => println!("{ruta} -> otro error: {e}"),
        }
    }
}
---
$ cargo run
bueno.txt -> puerto 8080
bajo.txt -> puerto reservado: 80
malo.txt -> otro error: el puerto de malo.txt
no-existe.txt -> no existe: uso el 8080
[codigo de salida: 0]
$ cargo run
error[E0004]: non-exhaustive patterns: `Err(ErrorPuerto::NoEsNumero(_, _))` not covered
  --> src/main.rs:29:15
   |
29 |         match leer_puerto(ruta) {
   |               ^^^^^^^^^^^^^^^^^ pattern `Err(ErrorPuerto::NoEsNumero(_, _))` not covered
   |
note: `Result<u16, ErrorPuerto>` defined here
  --> /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/core/src/result.rs:558:0
  ::: /rustc/58cf8f9c35b355199727627d07ae34a4e2846d67/library/core/src/result.rs:567:4
   |
   = note: not covered
   = note: the matched value is of type `Result<u16, ErrorPuerto>`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
   |
34 ~             Err(ErrorPuerto::FueraDeRango(p)) => println!("{ruta} -> puerto reservado: {p}"),
35 ~             Err(ErrorPuerto::NoEsNumero(_, _)) => todo!(),
   |

For more information about this error, try `rustc --explain E0004`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```

## parte3/04_panico

`bash parte3/04_panico/demo.sh` · código de salida `0` · 2026-12-04 12:58:47Z

```
--- a_indice.go
package main

import (
	"fmt"
	"os"
)

func main() {
	v := []int{1, 2, 3}
	i := len(os.Args) + 4 // 5, pero el compilador no lo sabe
	fmt.Println(v[i])
}
---
$ go run main.go
panic: runtime error: index out of range [5] with length 3

goroutine 1 [running]:
main.main()
	/tmp/g/p3_04/main.go:11 +0x14
exit status 2
[codigo de salida: 1]
--- a_indice.rs
fn main() {
    let v = vec![1, 2, 3];
    let i = std::env::args().count() + 4; // 5, pero el compilador no lo sabe
    println!("{}", v[i]);
}
---
$ cargo run

thread 'main' (417) panicked at src/main.rs:4:21:
index out of bounds: the len is 3 but the index is 5
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
[codigo de salida: 101]
--- b_unwrap.rs
fn main() {
    let puerto: u16 = "8080".parse().unwrap(); // unwrap: «si es un error, entra en pánico»
    println!("puerto {puerto}");
    let otro: u16 = "ochenta".parse().expect("el puerto tiene que ser un número");
    println!("puerto {otro}");
}
---
$ cargo run
puerto 8080

thread 'main' (457) panicked at src/main.rs:4:39:
el puerto tiene que ser un número: ParseIntError { kind: InvalidDigit }
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
[codigo de salida: 101]
--- c_recuperar.go
package main

import "fmt"

func seguro(v []int, i int) (n int, err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("recuperado: %v", r)
		}
	}()
	return v[i], nil
}

func main() {
	_, err := seguro([]int{1, 2, 3}, 5)
	fmt.Println(err)
	fmt.Println("el programa sigue")
}
---
$ go run main.go
recuperado: runtime error: index out of range [5] with length 3
el programa sigue
[codigo de salida: 0]
--- c_recuperar.rs
use std::panic;

fn main() {
    let r = panic::catch_unwind(|| {
        let v = vec![1, 2, 3];
        v[std::env::args().count() + 4]
    });
    println!("¿hubo pánico? {}", r.is_err());
    println!("el programa sigue");
}
---
$ cargo run

thread 'main' (532) panicked at src/main.rs:6:10:
index out of bounds: the len is 3 but the index is 5
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace
¿hubo pánico? true
el programa sigue
[codigo de salida: 0]
```

## parte3/05_ignorar_un_error

`bash parte3/05_ignorar_un_error/demo.sh` · código de salida `0` · 2026-12-04 12:58:47Z

```
--- a_ignorar.go
package main

import (
	"fmt"
	"os"
	"strconv"
)

func main() {
	os.Remove("no-existe.txt")            // el error se pierde sin aviso
	n, _ := strconv.Atoi("cuarenta")      // y este también: n vale 0
	fmt.Println("n =", n)
}
---
$ go run main.go
n = 0
[codigo de salida: 0]
$ go vet .
[codigo de salida: 0]
--- a_ignorar.rs
use std::fs;

fn main() {
    fs::remove_file("no-existe.txt"); // ignoro el Result
    let n: i32 = "cuarenta".parse().unwrap_or(0); // si lo ignoro, tengo que decirlo
    println!("n = {n}");
}
---
$ cargo run
warning: unused `Result` that must be used
 --> src/main.rs:4:5
  |
4 |     fs::remove_file("no-existe.txt"); // ignoro el Result
  |     ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  |
  = note: this `Result` may be an `Err` variant, which should be handled
  = note: `#[warn(unused_must_use)]` (part of `#[warn(unused)]`) on by default
help: use `let _ = ...` to ignore the resulting value
  |
4 |     let _ = fs::remove_file("no-existe.txt"); // ignoro el Result
  |     +++++++

n = 0
[codigo de salida: 0]
--- b_a_proposito.rs
use std::fs;

fn main() {
    let _ = fs::remove_file("no-existe.txt"); // «sé que puede fallar y no me importa»
    let n: i32 = "cuarenta".parse().unwrap_or(0);
    println!("n = {n}");
}
---
$ cargo run
n = 0
[codigo de salida: 0]
```

## parte3/06_nil_y_option

`bash parte3/06_nil_y_option/demo.sh` · código de salida `0` · 2026-12-04 12:58:47Z

```
--- a_buscar.go
package main

import "fmt"

type Config struct{ Puerto int }

func buscar(nombre string) *Config {
	if nombre == "api" {
		return &Config{8080}
	}
	return nil // no lo encontré
}

func main() {
	anios := map[string]int{"go": 2009, "rust": 2015}
	fmt.Println("zig:", anios["zig"]) // no está: el valor cero, sin aviso
	if _, ok := anios["zig"]; !ok {
		fmt.Println("zig no está")
	}
	fmt.Println("api:", buscar("api").Puerto)
	fmt.Println("web:", buscar("web").Puerto) // nil: pánico
}
---
$ go run main.go
zig: 0
zig no está
api: 8080
panic: runtime error: invalid memory address or nil pointer dereference
[signal SIGSEGV: segmentation violation code=0x1 addr=0x0 pc=0x49a09d]

goroutine 1 [running]:
main.main()
	/tmp/g/p3_06/main.go:21 +0x25d
exit status 2
[codigo de salida: 1]
--- a_buscar.rs
use std::collections::HashMap;

struct Config {
    puerto: u16,
}

fn buscar(nombre: &str) -> Option<Config> {
    if nombre == "api" { Some(Config { puerto: 8080 }) } else { None }
}

fn main() {
    let anios = HashMap::from([("go", 2009), ("rust", 2015)]);
    println!("zig: {:?}", anios.get("zig")); // Option: Some(valor) o None
    if anios.get("zig").is_none() {
        println!("zig no está");
    }
    println!("api: {}", buscar("api").puerto);
}
---
$ cargo run
error[E0609]: no field `puerto` on type `Option<Config>`
  --> src/main.rs:17:39
   |
17 |     println!("api: {}", buscar("api").puerto);
   |                                       ^^^^^^ unknown field
   |
help: one of the expressions' fields has a field of the same name
   |
17 |     println!("api: {}", buscar("api").unwrap().puerto);
   |                                       +++++++++

For more information about this error, try `rustc --explain E0609`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_con_option.rs
struct Config {
    puerto: u16,
}

fn buscar(nombre: &str) -> Option<Config> {
    if nombre == "api" { Some(Config { puerto: 8080 }) } else { None }
}

fn puerto_de(nombre: &str) -> Option<u16> {
    let c = buscar(nombre)?; // ? también sirve con Option: si es None, devuelve None
    Some(c.puerto)
}

fn main() {
    for nombre in ["api", "web"] {
        match buscar(nombre) {
            Some(c) => println!("{nombre}: {}", c.puerto),
            None => println!("{nombre}: no existe"),
        }
    }
    println!("{:?} {:?}", puerto_de("api"), puerto_de("web"));
    println!("web: {}", puerto_de("web").unwrap_or(80));
}
---
$ cargo run
api: 8080
web: no existe
Some(8080) None
web: 80
[codigo de salida: 0]
```
## parte4/01_implementar

`bash parte4/01_implementar/demo.sh` · código de salida `0` · 2026-12-04 13:01:50Z

```
--- a_formas.go
package main

import "fmt"

type Forma interface {
	Area() float64
}

type Circulo struct{ Radio float64 }
type Rectangulo struct{ Ancho, Alto float64 }

// Nadie dice «implemento Forma»: basta con tener el método.
func (c Circulo) Area() float64    { return 3.14159 * c.Radio * c.Radio }
func (r Rectangulo) Area() float64 { return r.Ancho * r.Alto }

func imprimir(f Forma) { fmt.Printf("%T: %.2f\n", f, f.Area()) }

func main() {
	imprimir(Circulo{1})
	imprimir(Rectangulo{2, 3})
}
---
$ go run main.go
main.Circulo: 3.14
main.Rectangulo: 6.00
[codigo de salida: 0]
--- a_formas.rs
trait Forma {
    fn area(&self) -> f64;
}

struct Circulo {
    radio: f64,
}
struct Rectangulo {
    ancho: f64,
    alto: f64,
}

// En Rust se dice explícitamente: impl Forma for ...
impl Forma for Circulo {
    fn area(&self) -> f64 {
        3.14159 * self.radio * self.radio
    }
}
impl Forma for Rectangulo {
    fn area(&self) -> f64 {
        self.ancho * self.alto
    }
}

fn imprimir(f: &impl Forma) {
    println!("{}: {:.2}", std::any::type_name_of_val(f), f.area());
}

fn main() {
    imprimir(&Circulo { radio: 1.0 });
    imprimir(&Rectangulo { ancho: 2.0, alto: 3.0 });
}
---
$ cargo run
ejemplo::Circulo: 3.14
ejemplo::Rectangulo: 6.00
[codigo de salida: 0]
--- b_falta.go
package main

import "fmt"

type Forma interface {
	Area() float64
}

type Triangulo struct{ Base, Alto float64 }

func (t Triangulo) Superficie() float64 { return t.Base * t.Alto / 2 } // otro nombre

func imprimir(f Forma) { fmt.Println(f.Area()) }

func main() {
	imprimir(Triangulo{2, 3})
}
---
$ go run main.go
# ejemplo
./main.go:16:11: cannot use Triangulo{…} (value of struct type Triangulo) as Forma value in argument to imprimir: Triangulo does not implement Forma (missing method Area)
[codigo de salida: 1]
--- b_falta.rs
trait Forma {
    fn area(&self) -> f64;
}

struct Triangulo {
    base: f64,
    alto: f64,
}

impl Triangulo {
    fn superficie(&self) -> f64 { // un método propio, no el del trait
        self.base * self.alto / 2.0
    }
}

fn imprimir(f: &impl Forma) {
    println!("{}", f.area());
}

fn main() {
    let t = Triangulo { base: 2.0, alto: 3.0 };
    println!("{}", t.superficie());
    imprimir(&t);
}
---
$ cargo run
error[E0277]: the trait bound `Triangulo: Forma` is not satisfied
  --> src/main.rs:23:14
   |
23 |     imprimir(&t);
   |     -------- ^^ unsatisfied trait bound
   |     |
   |     required by a bound introduced by this call
   |
help: the trait `Forma` is not implemented for `Triangulo`
  --> src/main.rs:5:1
   |
 5 | struct Triangulo {
   | ^^^^^^^^^^^^^^^^
help: this trait has no implementations, consider adding one
  --> src/main.rs:1:1
   |
 1 | trait Forma {
   | ^^^^^^^^^^^
note: required by a bound in `imprimir`
  --> src/main.rs:16:22
   |
16 | fn imprimir(f: &impl Forma) {
   |                      ^^^^^ required by this bound in `imprimir`

For more information about this error, try `rustc --explain E0277`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```

## parte4/02_lista_de_formas

`bash parte4/02_lista_de_formas/demo.sh` · código de salida `0` · 2026-12-04 13:03:03Z

```
--- a_lista.go
package main

import (
	"fmt"
	"unsafe"
)

type Forma interface{ Area() float64 }
type Circulo struct{ Radio float64 }
type Cuadrado struct{ Lado float64 }

func (c Circulo) Area() float64  { return 3.14159 * c.Radio * c.Radio }
func (c Cuadrado) Area() float64 { return c.Lado * c.Lado }

func main() {
	formas := []Forma{Circulo{1}, Cuadrado{2}, Circulo{0.5}}
	total := 0.0
	for _, f := range formas {
		total += f.Area()
	}
	fmt.Printf("%d formas, área total %.2f\n", len(formas), total)
	var f Forma = Circulo{1}
	fmt.Println("una interfaz ocupa", unsafe.Sizeof(f), "bytes: tipo + datos")
}
---
$ go run main.go
3 formas, área total 7.93
una interfaz ocupa 16 bytes: tipo + datos
[codigo de salida: 0]
--- a_lista.rs
trait Forma {
    fn area(&self) -> f64;
}
struct Circulo {
    radio: f64,
}
struct Cuadrado {
    lado: f64,
}
impl Forma for Circulo {
    fn area(&self) -> f64 {
        3.14159 * self.radio * self.radio
    }
}
impl Forma for Cuadrado {
    fn area(&self) -> f64 {
        self.lado * self.lado
    }
}

fn main() {
    // dyn Forma: «alguna Forma», como una interfaz de Go. Box: el dueño, en el heap.
    let formas: Vec<Box<dyn Forma>> = vec![
        Box::new(Circulo { radio: 1.0 }),
        Box::new(Cuadrado { lado: 2.0 }),
        Box::new(Circulo { radio: 0.5 }),
    ];
    let total: f64 = formas.iter().map(|f| f.area()).sum();
    println!("{} formas, área total {:.2}", formas.len(), total);
    println!("un Box<dyn Forma> ocupa {} bytes: datos + tabla", size_of::<Box<dyn Forma>>());
    println!("un &Circulo ocupa {} bytes: solo el puntero", size_of::<&Circulo>());
}
---
$ cargo run
3 formas, área total 7.93
un Box<dyn Forma> ocupa 16 bytes: datos + tabla
un &Circulo ocupa 8 bytes: solo el puntero
[codigo de salida: 0]
--- b_sin_dyn.rs
trait Forma {
    fn area(&self) -> f64;
}
struct Circulo {
    radio: f64,
}
struct Cuadrado {
    lado: f64,
}
impl Forma for Circulo {
    fn area(&self) -> f64 {
        3.14159 * self.radio * self.radio
    }
}
impl Forma for Cuadrado {
    fn area(&self) -> f64 {
        self.lado * self.lado
    }
}

fn main() {
    let formas = vec![Circulo { radio: 1.0 }, Cuadrado { lado: 2.0 }];
    println!("{}", formas.len());
}
---
$ cargo run
error[E0308]: mismatched types
  --> src/main.rs:22:47
   |
22 |     let formas = vec![Circulo { radio: 1.0 }, Cuadrado { lado: 2.0 }];
   |                                               ^^^^^^^^^^^^^^^^^^^^^^ expected `Circulo`, found `Cuadrado`

For more information about this error, try `rustc --explain E0308`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- c_switch.go
package main

import "fmt"

type Forma interface{ isForma() }
type Circulo struct{ Radio float64 }
type Cuadrado struct{ Lado float64 }
type Triangulo struct{ Base, Alto float64 } // nueva, y el switch no se enteró

func (Circulo) isForma()   {}
func (Cuadrado) isForma()  {}
func (Triangulo) isForma() {}

func area(f Forma) float64 {
	switch f := f.(type) {
	case Circulo:
		return 3.14159 * f.Radio * f.Radio
	case Cuadrado:
		return f.Lado * f.Lado
	}
	return 0 // el triángulo cae aquí, en silencio
}

func main() {
	for _, f := range []Forma{Circulo{1}, Cuadrado{2}, Triangulo{2, 3}} {
		fmt.Printf("%T: %.2f\n", f, area(f))
	}
}
---
$ go run main.go
main.Circulo: 3.14
main.Cuadrado: 4.00
main.Triangulo: 0.00
[codigo de salida: 0]
--- c_enum.rs
// Si las formas son un conjunto cerrado, en Rust lo normal es un enum: sin Box, sin tabla.
enum Forma {
    Circulo { radio: f64 },
    Cuadrado { lado: f64 },
    Triangulo { base: f64, alto: f64 }, // nueva: el match de abajo no compila hasta cubrirla
}

fn area(f: &Forma) -> f64 {
    match f {
        Forma::Circulo { radio } => 3.14159 * radio * radio,
        Forma::Cuadrado { lado } => lado * lado,
    }
}

fn main() {
    let formas = [
        Forma::Circulo { radio: 1.0 },
        Forma::Cuadrado { lado: 2.0 },
        Forma::Triangulo { base: 2.0, alto: 3.0 },
    ];
    for f in &formas {
        println!("{:.2}", area(f));
    }
}
---
$ cargo run
error[E0004]: non-exhaustive patterns: `&Forma::Triangulo { .. }` not covered
  --> src/main.rs:9:11
   |
 9 |     match f {
   |           ^ pattern `&Forma::Triangulo { .. }` not covered
   |
note: `Forma` defined here
  --> src/main.rs:2:6
   |
 2 | enum Forma {
   |      ^^^^^
...
 5 |     Triangulo { base: f64, alto: f64 }, // nueva: el match de abajo no compila hasta cubrirla
   |     --------- not covered
   = note: the matched value is of type `&Forma`
help: ensure that all possible cases are being handled by adding a match arm with a wildcard pattern or an explicit pattern as shown
   |
11 ~         Forma::Cuadrado { lado } => lado * lado,
12 ~         &Forma::Triangulo { .. } => todo!(),
   |

For more information about this error, try `rustc --explain E0004`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- d_enum_completo.rs
// Si las formas son un conjunto cerrado, en Rust lo normal es un enum: sin Box, sin tabla.
enum Forma {
    Circulo { radio: f64 },
    Cuadrado { lado: f64 },
    Triangulo { base: f64, alto: f64 }, // nueva: y el match la cubre
}

fn area(f: &Forma) -> f64 {
    match f {
        Forma::Circulo { radio } => 3.14159 * radio * radio,
        Forma::Cuadrado { lado } => lado * lado,
        Forma::Triangulo { base, alto } => base * alto / 2.0,
    }
}

fn main() {
    let formas = [
        Forma::Circulo { radio: 1.0 },
        Forma::Cuadrado { lado: 2.0 },
        Forma::Triangulo { base: 2.0, alto: 3.0 },
    ];
    for f in &formas {
        println!("{:.2}", area(f));
    }
}
---
$ cargo run
3.14
4.00
3.00
[codigo de salida: 0]
```

## parte4/03_stringer_y_display

`bash parte4/03_stringer_y_display/demo.sh` · código de salida `0` · 2026-12-04 13:01:50Z

```
--- a_imprimir.go
package main

import "fmt"

type Version struct{ Mayor, Menor int }

func (v Version) String() string { return fmt.Sprintf("v%d.%d", v.Mayor, v.Menor) }

type Punto struct{ X, Y int } // sin String()

func main() {
	fmt.Println(Version{1, 27})  // fmt busca String() solo
	fmt.Println(Punto{3, 4})     // sin String(): imprime los campos
	fmt.Printf("%+v\n", Punto{3, 4})
}
---
$ go run main.go
v1.27
{3 4}
{X:3 Y:4}
[codigo de salida: 0]
--- a_imprimir.rs
use std::fmt;

struct Version {
    mayor: u32,
    menor: u32,
}

impl fmt::Display for Version {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "v{}.{}", self.mayor, self.menor)
    }
}

#[derive(Debug)] // Debug lo escribe el compilador: es el %+v de Go
struct Punto {
    x: i32,
    y: i32,
}

fn main() {
    println!("{}", Version { mayor: 1, menor: 99 }); // {} usa Display
    let p = Punto { x: 3, y: 4 };
    println!("{:?} está a {} del origen", p, p.x.abs() + p.y.abs()); // {:?} usa Debug
}
---
$ cargo run
v1.99
Punto { x: 3, y: 4 } está a 7 del origen
[codigo de salida: 0]
--- b_sin_display.rs
#[derive(Debug)]
struct Punto {
    x: i32,
    y: i32,
}

fn main() {
    println!("{}", Punto { x: 3, y: 4 }); // {} pide Display, y Punto solo tiene Debug
}
---
$ cargo run
error[E0277]: `Punto` doesn't implement `std::fmt::Display`
 --> src/main.rs:8:20
  |
8 |     println!("{}", Punto { x: 3, y: 4 }); // {} pide Display, y Punto solo tiene Debug
  |               --   ^^^^^^^^^^^^^^^^^^^^ `Punto` cannot be formatted with the default formatter
  |               |
  |               required by this formatting parameter
  |
help: the trait `std::fmt::Display` is not implemented for `Punto`
 --> src/main.rs:2:1
  |
2 | struct Punto {
  | ^^^^^^^^^^^^
  = note: in format strings you may be able to use `{:?}` (or `{:#?}` for pretty-print) instead

For more information about this error, try `rustc --explain E0277`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```

## parte4/04_la_interfaz_nil

`bash parte4/04_la_interfaz_nil/demo.sh` · código de salida `0` · 2026-12-04 13:01:50Z

```
--- a_trampa.go
package main

import "fmt"

type ErrValidacion struct{ Campo string }

func (e *ErrValidacion) Error() string { return "campo inválido" }

func validar(nombre string) error {
	var err *ErrValidacion // nil... de tipo *ErrValidacion
	if nombre == "" {
		err = &ErrValidacion{"nombre"}
	}
	return err // una interfaz con tipo y sin valor: NO es nil
}

func main() {
	err := validar("Ana")
	fmt.Println("¿err es nil?", err == nil)
	fmt.Printf("lo que hay dentro: %T, %v\n", err, err == (*ErrValidacion)(nil))
	if err != nil {
		fmt.Println("¡error!", err)
	}
}
---
$ go run main.go
¿err es nil? false
lo que hay dentro: *main.ErrValidacion, true
¡error! campo inválido
[codigo de salida: 0]
--- a_trampa.rs
#[derive(Debug)]
struct ErrValidacion {
    campo: &'static str,
}

// No hay nil: o Ok(()) o Err(algo). No existe «un error vacío que no está vacío».
fn validar(nombre: &str) -> Result<(), ErrValidacion> {
    if nombre.is_empty() {
        return Err(ErrValidacion { campo: "nombre" });
    }
    Ok(())
}

fn main() {
    println!("{:?}", validar("Ana"));
    println!("{:?}", validar(""));
    if let Err(e) = validar("") {
        println!("campo inválido: {}", e.campo);
    }
}
---
$ cargo run
Ok(())
Err(ErrValidacion { campo: "nombre" })
campo inválido: nombre
[codigo de salida: 0]
```

## parte4/05_metodos_por_defecto

`bash parte4/05_metodos_por_defecto/demo.sh` · código de salida `0` · 2026-12-04 13:01:50Z

```
--- a_describir.go
package main

import "fmt"

type Forma interface {
	Area() float64
	Nombre() string
}

// Go no tiene métodos por defecto en una interfaz: se escribe una función aparte.
func Describir(f Forma) string {
	return fmt.Sprintf("%s de área %.2f", f.Nombre(), f.Area())
}

type Cuadrado struct{ Lado float64 }

func (c Cuadrado) Area() float64  { return c.Lado * c.Lado }
func (c Cuadrado) Nombre() string { return "cuadrado" }

func main() {
	fmt.Println(Describir(Cuadrado{3}))
}
---
$ go run main.go
cuadrado de área 9.00
[codigo de salida: 0]
--- a_describir.rs
trait Forma {
    fn area(&self) -> f64;
    fn nombre(&self) -> String;
    // Un método con cuerpo: lo heredan todos los que implementan Forma.
    fn describir(&self) -> String {
        format!("{} de área {:.2}", self.nombre(), self.area())
    }
}

struct Cuadrado {
    lado: f64,
}
struct Punto;

impl Forma for Cuadrado {
    fn area(&self) -> f64 {
        self.lado * self.lado
    }
    fn nombre(&self) -> String {
        "cuadrado".into()
    }
}

impl Forma for Punto {
    fn area(&self) -> f64 {
        0.0
    }
    fn nombre(&self) -> String {
        "punto".into()
    }
    fn describir(&self) -> String { // y el que quiera, lo cambia
        "un punto no tiene área".into()
    }
}

fn main() {
    println!("{}", Cuadrado { lado: 3.0 }.describir());
    println!("{}", Punto.describir());
}
---
$ cargo run
cuadrado de área 9.00
un punto no tiene área
[codigo de salida: 0]
```

## parte4/06_tipos_ajenos

`bash parte4/06_tipos_ajenos/demo.sh` · código de salida `0` · 2026-12-04 13:01:50Z

```
--- a_metodo_en_int.go
package main

import "fmt"

func (n int) Doble() int { return n * 2 } // un método en un tipo que no es mío

func main() {
	n := 21
	fmt.Println(n.Doble())
}
---
$ go run main.go
# ejemplo
./main.go:5:9: cannot define new methods on non-local type int
./main.go:9:16: n.Doble undefined (type int has no field or method Doble)
[codigo de salida: 1]
--- b_tipo_propio.go
package main

import "fmt"

type Numero int // en Go hay que declarar un tipo nuevo

func (n Numero) Doble() Numero { return n * 2 }

func main() {
	fmt.Println(Numero(21).Doble())
}
---
$ go run main.go
42
[codigo de salida: 0]
--- a_trait_en_i32.rs
trait Doble {
    fn doble(&self) -> Self;
}

impl Doble for i32 { // mi trait, en un tipo que no es mío: permitido
    fn doble(&self) -> i32 {
        self * 2
    }
}

fn main() {
    println!("{}", 21.doble());
}
---
$ cargo run
42
[codigo de salida: 0]
--- b_huerfano.rs
use std::fmt;

// Un trait ajeno (Display) en un tipo ajeno (Vec<i32>): la regla del huérfano lo prohíbe.
impl fmt::Display for Vec<i32> {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{} números", self.len())
    }
}

fn main() {
    println!("{}", vec![1, 2, 3]);
}
---
$ cargo run
error[E0117]: only traits defined in the current crate can be implemented for types defined outside of the crate
 --> src/main.rs:4:1
  |
4 | impl fmt::Display for Vec<i32> {
  | ^^^^^^^^^^^^^^^^^^^^^^--------
  |                       |
  |                       `Vec` is not defined in the current crate
  |
  = note: impl doesn't have any local type before any uncovered type parameters
  = note: for more information see https://doc.rust-lang.org/reference/items/implementations.html#orphan-rules
  = note: define and implement a trait or new type instead

For more information about this error, try `rustc --explain E0117`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```
## parte5/01_una_funcion_generica

`bash parte5/01_una_funcion_generica/demo.sh` · código de salida `0` · 2026-12-04 13:05:33Z

```
--- a_max.go
package main

import (
	"cmp"
	"fmt"
)

func Max[T cmp.Ordered](a, b T) T {
	if a > b {
		return a
	}
	return b
}

func main() {
	fmt.Println(Max(3, 7), Max(2.5, 1.5), Max("go", "rust"))
}
---
$ go run main.go
7 2.5 rust
[codigo de salida: 0]
--- a_max.rs
fn max<T: PartialOrd>(a: T, b: T) -> T {
    if a > b { a } else { b }
}

fn main() {
    println!("{} {} {}", max(3, 7), max(2.5, 1.5), max("go", "rust"));
}
---
$ cargo run
7 2.5 rust
[codigo de salida: 0]
--- b_sin_restriccion.go
package main

import "fmt"

func Max[T any](a, b T) T { // any: cualquier tipo, pero entonces no sé compararlos
	if a > b {
		return a
	}
	return b
}

func main() {
	fmt.Println(Max(3, 7))
}
---
$ go run main.go
# ejemplo
./main.go:6:5: invalid operation: a > b (type parameter T cannot use operator >)
[codigo de salida: 1]
--- b_sin_restriccion.rs
fn max<T>(a: T, b: T) -> T { // sin restricción: no sé compararlos
    if a > b { a } else { b }
}

fn main() {
    println!("{}", max(3, 7));
}
---
$ cargo run
error[E0369]: binary operation `>` cannot be applied to type `T`
 --> src/main.rs:2:10
  |
2 |     if a > b { a } else { b }
  |        - ^ - T
  |        |
  |        T
  |
help: consider restricting type parameter `T` with trait `PartialOrd`
  |
1 | fn max<T: std::cmp::PartialOrd>(a: T, b: T) -> T { // sin restricción: no sé compararlos
  |         ++++++++++++++++++++++

For more information about this error, try `rustc --explain E0369`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```

## parte5/02_un_tipo_generico

`bash parte5/02_un_tipo_generico/demo.sh` · código de salida `0` · 2026-12-04 13:05:33Z

```
--- a_pila.go
package main

import "fmt"

type Pila[T any] struct {
	items []T
}

func (p *Pila[T]) Push(x T) { p.items = append(p.items, x) }

func (p *Pila[T]) Pop() (T, bool) {
	var cero T
	if len(p.items) == 0 {
		return cero, false // el valor cero de T y un bool
	}
	x := p.items[len(p.items)-1]
	p.items = p.items[:len(p.items)-1]
	return x, true
}

func main() {
	var p Pila[string]
	p.Push("go")
	p.Push("rust")
	for {
		x, ok := p.Pop()
		if !ok {
			break
		}
		fmt.Println("saco", x)
	}
	x, ok := p.Pop()
	fmt.Printf("vacía: %q %v\n", x, ok)
}
---
$ go run main.go
saco rust
saco go
vacía: "" false
[codigo de salida: 0]
--- a_pila.rs
struct Pila<T> {
    items: Vec<T>,
}

impl<T> Pila<T> {
    fn new() -> Self {
        Pila { items: Vec::new() }
    }
    fn push(&mut self, x: T) {
        self.items.push(x);
    }
    fn pop(&mut self) -> Option<T> { // no hace falta un «valor cero»: None
        self.items.pop()
    }
}

fn main() {
    let mut p = Pila::new(); // T se deduce del primer push
    p.push("go");
    p.push("rust");
    while let Some(x) = p.pop() {
        println!("saco {x}");
    }
    println!("vacía: {:?}", p.pop());
}
---
$ cargo run
saco rust
saco go
vacía: None
[codigo de salida: 0]
```

## parte5/03_restricciones

`bash parte5/03_restricciones/demo.sh` · código de salida `0` · 2026-12-04 13:06:44Z

```
--- a_sumar.go
package main

import "fmt"

type Numero interface {
	~int | ~int64 | ~float64 // un conjunto de tipos; ~ incluye los tipos que se basan en ellos
}

func Sumar[T Numero](v []T) T {
	var total T
	for _, x := range v {
		total += x
	}
	return total
}

type Pesos float64 // un tipo propio, basado en float64

func main() {
	fmt.Println(Sumar([]int{1, 2, 3}))
	fmt.Println(Sumar([]float64{0.5, 0.25}))
	fmt.Println(Sumar([]Pesos{10.5, 20}))
}
---
$ go run main.go
6
0.75
30.5
[codigo de salida: 0]
--- a_sumar.rs
use std::ops::Add;

// No hay «conjuntos de tipos»: se pide lo que se usa. Que se pueda sumar, copiar y empezar en cero.
fn sumar<T: Add<Output = T> + Copy + Default>(v: &[T]) -> T {
    let mut total = T::default();
    for &x in v {
        total = total + x;
    }
    total
}

#[derive(Debug, Clone, Copy, Default)]
struct Pesos(f64); // un tipo propio, que envuelve un f64

fn main() {
    println!("{}", sumar(&[1, 2, 3]));
    println!("{}", sumar(&[0.5, 0.25]));
    println!("{:?}", sumar(&[Pesos(10.5), Pesos(20.0)]));
}
---
$ cargo run
error[E0277]: cannot add `Pesos` to `Pesos`
  --> src/main.rs:18:28
   |
18 |     println!("{:?}", sumar(&[Pesos(10.5), Pesos(20.0)]));
   |                      ----- ^^^^^^^^^^^^^^^^^^^^^^^^^^^ no implementation for `Pesos + Pesos`
   |                      |
   |                      required by a bound introduced by this call
   |
help: the trait `Add` is not implemented for `Pesos`
  --> src/main.rs:13:1
   |
13 | struct Pesos(f64); // un tipo propio, que envuelve un f64
   | ^^^^^^^^^^^^
note: required by a bound in `sumar`
  --> src/main.rs:4:13
   |
 4 | fn sumar<T: Add<Output = T> + Copy + Default>(v: &[T]) -> T {
   |             ^^^^^^^^^^^^^^^ required by this bound in `sumar`

For more information about this error, try `rustc --explain E0277`.
error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
--- b_pesos_con_add.rs
use std::ops::Add;

fn sumar<T: Add<Output = T> + Copy + Default>(v: &[T]) -> T {
    let mut total = T::default();
    for &x in v {
        total = total + x;
    }
    total
}

#[derive(Debug, Clone, Copy, Default)]
struct Pesos(f64);

impl Add for Pesos { // ahora Pesos sabe sumarse: cumple la restricción
    type Output = Pesos;
    fn add(self, otro: Pesos) -> Pesos {
        Pesos(self.0 + otro.0)
    }
}

fn main() {
    println!("{:?}", sumar(&[Pesos(10.5), Pesos(20.0)]));
}
---
$ cargo run
Pesos(30.5)
[codigo de salida: 0]
--- c_largo.go
package main

import "fmt"

// ¿Un genérico sobre el LARGO de un arreglo? En Go, un parámetro de tipo no puede ser un número.
func Suma[N int](a [N]int) int {
	t := 0
	for _, x := range a {
		t += x
	}
	return t
}

func main() {
	fmt.Println(Suma([3]int{1, 2, 3}))
}
---
$ go run main.go
# ejemplo
./main.go:6:21: invalid array length N
[codigo de salida: 1]
--- c_largo.rs
// Const generics: N es un número que se conoce al compilar, y es parte del tipo.
fn suma<const N: usize>(a: [i32; N]) -> i32 {
    a.iter().sum()
}

fn primeros<const N: usize>(v: &[u8]) -> [u8; N] {
    v[..N].try_into().unwrap()
}

fn main() {
    println!("{} {}", suma([1, 2, 3]), suma([10; 5]));
    let cabecera: [u8; 4] = primeros(b"GOLANDIA");
    println!("{:?} {}", cabecera, std::str::from_utf8(&cabecera).unwrap());
}
---
$ cargo run
6 50
[71, 79, 76, 65] GOLA
[codigo de salida: 0]
```

## parte5/04_metodos_genericos

`bash parte5/04_metodos_genericos/demo.sh` · código de salida `0` · 2026-12-04 13:05:33Z

```
--- a_map.go
package main

import (
	"fmt"
	"strings"
)

type Lista[T any] struct{ items []T }

// Go 1.27: un método puede tener sus propios parámetros de tipo (antes, solo las funciones).
func (l Lista[T]) Map[U any](f func(T) U) Lista[U] {
	out := Lista[U]{}
	for _, x := range l.items {
		out.items = append(out.items, f(x))
	}
	return out
}

func main() {
	nombres := Lista[string]{[]string{"go", "rust", "zig"}}
	largos := nombres.Map(func(s string) int { return len(s) })
	mayus := nombres.Map(strings.ToUpper)
	fmt.Println(largos.items, mayus.items)
}
---
$ go run main.go
[2 4 3] [GO RUST ZIG]
[codigo de salida: 0]
--- a_map.rs
struct Lista<T> {
    items: Vec<T>,
}

impl<T> Lista<T> {
    // T es de la lista; U es solo de este método.
    fn map<U>(self, f: impl Fn(T) -> U) -> Lista<U> {
        Lista { items: self.items.into_iter().map(f).collect() }
    }
}

fn main() {
    let nombres = Lista { items: vec!["go", "rust", "zig"] };
    let largos = Lista { items: nombres.items.clone() }.map(|s| s.len());
    let mayus = nombres.map(|s| s.to_uppercase());
    println!("{:?} {:?}", largos.items, mayus.items);
}
---
$ cargo run
[2, 4, 3] ["GO", "RUST", "ZIG"]
[codigo de salida: 0]
```

## parte5/05_por_dentro

`bash parte5/05_por_dentro/demo.sh` · código de salida `0` · 2026-12-04 13:05:33Z

```
--- max.go
package main

import (
	"cmp"
	"fmt"
)

//go:noinline
func Max[T cmp.Ordered](a, b T) T {
	if a > b {
		return a
	}
	return b
}

type Id int

func main() {
	fmt.Println(Max(3, 7), Max(Id(1), Id(2)), Max(int64(4), int64(5)))
	fmt.Println(Max(2.5, 1.5), Max("go", "rust"))
}
---
$ go run main.go
7 2 5
2.5 rust
[codigo de salida: 0]
$ go tool nm max-go | grep "main.Max\[" | grep " T "
main.Max[go.shape.float64]
main.Max[go.shape.int64]
main.Max[go.shape.int]
main.Max[go.shape.string]
--- max.rs
#[inline(never)]
fn max<T: PartialOrd>(a: T, b: T) -> T {
    if a > b { a } else { b }
}

#[derive(PartialEq, PartialOrd, Debug, Clone, Copy)]
struct Id(i64);

fn main() {
    println!("{} {:?} {}", max(3, 7), max(Id(1), Id(2)), max(4i64, 5i64));
    println!("{} {}", max(2.5, 1.5), max("go", "rust"));
}
---
$ cargo run
7 Id(2) 5
2.5 rust
[codigo de salida: 0]
$ RUSTFLAGS="-C symbol-mangling-version=v0" cargo build
$ nm -C target/debug/ejemplo | grep "ejemplo::max"
ejemplo::max::<&str>
ejemplo::max::<ejemplo::Id>
ejemplo::max::<f64>
ejemplo::max::<i32>
ejemplo::max::<i64>
```

## parte5/06_iteradores

`bash parte5/06_iteradores/demo.sh` · código de salida `0` · 2026-12-04 13:05:33Z

```
--- a_pares.go
package main

import (
	"fmt"
	"iter"
	"slices"
)

// Go 1.23+: un iterador es una función que llama a yield por cada valor.
func Pares(v []int) iter.Seq[int] {
	return func(yield func(int) bool) {
		for _, x := range v {
			if x%2 == 0 && !yield(x) {
				return
			}
		}
	}
}

func main() {
	v := []int{1, 2, 3, 4, 5, 6}
	suma := 0
	for x := range Pares(v) {
		suma += x * x
	}
	fmt.Println("suma de cuadrados de pares:", suma)
	fmt.Println(slices.Collect(Pares(v)))
}
---
$ go run main.go
suma de cuadrados de pares: 56
[2 4 6]
[codigo de salida: 0]
--- a_pares.rs
fn main() {
    let v = vec![1, 2, 3, 4, 5, 6];
    // Iterator: una cadena de adaptadores, perezosa, que el compilador junta en un solo bucle.
    let suma: i32 = v.iter().filter(|x| *x % 2 == 0).map(|x| x * x).sum();
    println!("suma de cuadrados de pares: {suma}");
    let pares: Vec<i32> = v.iter().copied().filter(|x| x % 2 == 0).collect();
    println!("{:?}", pares);
}
---
$ cargo run
suma de cuadrados de pares: 56
[2, 4, 6]
[codigo de salida: 0]
```
## parte6/01_lanzar

`bash parte6/01_lanzar/demo.sh` · código de salida `0` · 2026-12-04 13:10:04Z

```
--- a_lanzar.go
package main

import (
	"fmt"
	"sync"
	"time"
)

func trabajo(id int) int {
	time.Sleep(100 * time.Millisecond) // como si esperara una respuesta de red
	return id * id
}

func main() {
	inicio := time.Now()
	resultados := make([]int, 4)
	var wg sync.WaitGroup
	for i := range 4 {
		wg.Go(func() { resultados[i] = trabajo(i) }) // go trabajo(i), y wg.Done al terminar
	}
	wg.Wait()
	fmt.Println(resultados, "en", time.Since(inicio).Round(10*time.Millisecond))
}
---
$ go run main.go
[0 1 4 9] en 100ms
[codigo de salida: 0]
--- a_hilos.rs
use std::thread;
use std::time::{Duration, Instant};

fn trabajo(id: u64) -> u64 {
    thread::sleep(Duration::from_millis(100));
    id * id
}

fn main() {
    let inicio = Instant::now();
    // Un hilo del sistema operativo por trabajo. join() espera y devuelve el resultado.
    let hilos: Vec<_> = (0..4).map(|i| thread::spawn(move || trabajo(i))).collect();
    let resultados: Vec<u64> = hilos.into_iter().map(|h| h.join().unwrap()).collect();
    println!("{:?} en {}ms", resultados, inicio.elapsed().as_millis() / 10 * 10);
}
---
$ cargo run
[0, 1, 4, 9] en 100ms
[codigo de salida: 0]
--- b_tokio.rs
use std::time::{Duration, Instant};

async fn trabajo(id: u64) -> u64 {
    tokio::time::sleep(Duration::from_millis(100)).await; // espera sin ocupar el hilo
    id * id
}

#[tokio::main] // arranca el runtime de Tokio: lo que en Go viene de serie
async fn main() {
    let inicio = Instant::now();
    let tareas: Vec<_> = (0..4).map(|i| tokio::spawn(trabajo(i))).collect();
    let mut resultados = Vec::new();
    for t in tareas {
        resultados.push(t.await.unwrap());
    }
    println!("{:?} en {}ms", resultados, inicio.elapsed().as_millis() / 10 * 10);
}
---
$ cargo run
[0, 1, 4, 9] en 100ms
[codigo de salida: 0]
```

## parte6/02_canales

`bash parte6/02_canales/demo.sh` · código de salida `0` · 2026-12-04 13:10:04Z

```
--- a_canal.go
package main

import (
	"fmt"
	"sync"
)

func main() {
	ch := make(chan int, 16)
	var wg sync.WaitGroup
	for p := range 4 { // cuatro productores
		wg.Go(func() {
			for i := 1; i <= 25; i++ {
				ch <- p*25 + i
			}
		})
	}
	go func() { wg.Wait(); close(ch) }() // cuando terminan todos, cierro el canal

	suma, n := 0, 0
	for x := range ch { // el range termina cuando el canal se cierra
		suma += x
		n++
	}
	fmt.Println("recibí", n, "números, suma", suma)
}
---
$ go run main.go
recibí 100 números, suma 5050
[codigo de salida: 0]
--- a_canal.rs
use tokio::sync::mpsc;

#[tokio::main]
async fn main() {
    let (tx, mut rx) = mpsc::channel::<u32>(16);
    for p in 0..4 { // cuatro productores, cada uno con su copia del emisor
        let tx = tx.clone();
        tokio::spawn(async move {
            for i in 1..=25 {
                tx.send(p * 25 + i).await.unwrap();
            }
        }); // aquí se suelta esta copia de tx
    }
    drop(tx); // suelto el original: cuando no queda ningún emisor, el canal se cierra solo

    let (mut suma, mut n) = (0, 0);
    while let Some(x) = rx.recv().await { // None cuando el canal se cierra
        suma += x;
        n += 1;
    }
    println!("recibí {n} números, suma {suma}");
}
---
$ cargo run
recibí 100 números, suma 5050
[codigo de salida: 0]
# b_sin_drop.rs: sin soltar el emisor original (lo corto a los 3 segundos)
$ timeout 3 cargo run
[codigo de salida: 124]
```

## parte6/03_diez_mil

`bash parte6/03_diez_mil/demo.sh` · código de salida `0` · 2026-12-04 13:10:04Z

```
--- goroutines.go
package main

import (
	"fmt"
	"sync"
	"time"
)

func main() {
	var wg sync.WaitGroup
	for range 10_000 {
		wg.Go(func() { time.Sleep(time.Second) }) // diez mil goroutines esperando a la vez
	}
	wg.Wait()
	fmt.Println("10000 goroutines terminadas")
}
---
--- hilos.rs
use std::thread;
use std::time::Duration;

fn main() {
    let hilos: Vec<_> = (0..10_000)
        .map(|_| thread::spawn(|| thread::sleep(Duration::from_secs(1)))) // diez mil hilos del sistema
        .collect();
    for h in hilos {
        h.join().unwrap();
    }
    println!("10000 hilos terminados");
}
---
--- tareas.rs
use std::time::Duration;

#[tokio::main]
async fn main() {
    let tareas: Vec<_> = (0..10_000)
        .map(|_| tokio::spawn(tokio::time::sleep(Duration::from_secs(1)))) // diez mil tareas de Tokio
        .collect();
    for t in tareas {
        t.await.unwrap();
    }
    println!("10000 tareas terminadas");
}
---
$ go build -o goroutines .
$ cargo build --release   (hilos.rs y tareas.rs)
# corrida 1
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./goroutines
10000 goroutines terminadas
1.01 s · 28872 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./hilos
10000 hilos terminados
1.24 s · 96248 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./tareas
10000 tareas terminadas
1.00 s · 6712 KB de memoria máxima
# corrida 2
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./goroutines
10000 goroutines terminadas
1.01 s · 29256 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./hilos
10000 hilos terminados
1.23 s · 95972 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" ./tareas
10000 tareas terminadas
1.00 s · 6680 KB de memoria máxima
```

## parte6/04_no_bloquees

`bash parte6/04_no_bloquees/demo.sh` · código de salida `0` · 2026-12-04 13:10:04Z

```
--- a_dormir.go
package main

import (
	"fmt"
	"runtime"
	"sync"
	"time"
)

func main() {
	runtime.GOMAXPROCS(1) // un solo hilo para ejecutar goroutines
	inicio := time.Now()
	var wg sync.WaitGroup
	for range 3 {
		wg.Go(func() { time.Sleep(time.Second) }) // time.Sleep no bloquea el hilo: aparca la goroutine
	}
	wg.Wait()
	fmt.Println("3 esperas de 1 s en", time.Since(inicio).Round(100*time.Millisecond))
}
---
$ go run main.go
3 esperas de 1 s en 1s
[codigo de salida: 0]
--- a_dormir_mal.rs
use std::time::{Duration, Instant};

#[tokio::main(flavor = "current_thread")] // un solo hilo para ejecutar tareas
async fn main() {
    let inicio = Instant::now();
    let tareas: Vec<_> = (0..3)
        .map(|_| tokio::spawn(async { std::thread::sleep(Duration::from_secs(1)) })) // bloquea el hilo
        .collect();
    for t in tareas {
        t.await.unwrap();
    }
    println!("3 esperas de 1 s en {:.1} s", inicio.elapsed().as_secs_f64());
}
---
$ cargo run
3 esperas de 1 s en 3.0 s
[codigo de salida: 0]
--- b_dormir_bien.rs
use std::time::{Duration, Instant};

#[tokio::main(flavor = "current_thread")]
async fn main() {
    let inicio = Instant::now();
    let tareas: Vec<_> = (0..3)
        .map(|_| tokio::spawn(async { tokio::time::sleep(Duration::from_secs(1)).await })) // cede el hilo
        .collect();
    for t in tareas {
        t.await.unwrap();
    }
    println!("3 esperas de 1 s en {:.1} s", inicio.elapsed().as_secs_f64());
}
---
$ cargo run
3 esperas de 1 s en 1.0 s
[codigo de salida: 0]
--- c_sin_await.rs
async fn guardar() {
    println!("guardado");
}

#[tokio::main]
async fn main() {
    guardar(); // sin .await: el futuro se crea y se tira; no se ejecuta
    println!("fin de main");
}
---
$ cargo run
warning: unused implementer of `Future` that must be used
 --> src/main.rs:7:5
  |
7 |     guardar(); // sin .await: el futuro se crea y se tira; no se ejecuta
  |     ^^^^^^^^^
  |
  = note: futures do nothing unless you `.await` or poll them
  = note: `#[warn(unused_must_use)]` (part of `#[warn(unused)]`) on by default

fin de main
[codigo de salida: 0]
```

## parte6/05_select_y_timeout

`bash parte6/05_select_y_timeout/demo.sh` · código de salida `0` · 2026-12-04 13:10:04Z

```
--- a_timeout.go
package main

import (
	"context"
	"fmt"
	"time"
)

func consulta(ctx context.Context, dura time.Duration) (string, error) {
	select {
	case <-time.After(dura):
		return "respuesta", nil
	case <-ctx.Done(): // alguien canceló, o se acabó el tiempo
		return "", ctx.Err()
	}
}

func main() {
	for _, dura := range []time.Duration{200 * time.Millisecond, 2 * time.Second} {
		ctx, cancel := context.WithTimeout(context.Background(), 500*time.Millisecond)
		inicio := time.Now()
		r, err := consulta(ctx, dura)
		cancel()
		fmt.Printf("consulta de %v: %q, error %v (%v)\n", dura, r, err, time.Since(inicio).Round(100*time.Millisecond))
	}
}
---
$ go run main.go
consulta de 200ms: "respuesta", error <nil> (200ms)
consulta de 2s: "", error context deadline exceeded (500ms)
[codigo de salida: 0]
--- a_timeout.rs
use std::time::{Duration, Instant};
use tokio::time::{sleep, timeout};

async fn consulta(dura: Duration) -> &'static str {
    sleep(dura).await;
    "respuesta"
}

#[tokio::main]
async fn main() {
    for ms in [200, 2000] {
        let inicio = Instant::now();
        // timeout envuelve cualquier futuro. Si vence, el futuro se SUELTA: drop lo cancela.
        let r = timeout(Duration::from_millis(500), consulta(Duration::from_millis(ms))).await;
        println!("consulta de {ms}ms: {:?} ({:.1} s)", r, inicio.elapsed().as_secs_f64());
    }
}
---
$ cargo run
consulta de 200ms: Ok("respuesta") (0.2 s)
consulta de 2000ms: Err(Elapsed(())) (0.5 s)
[codigo de salida: 0]
--- b_select.go
package main

import (
	"fmt"
	"time"
)

func main() {
	rapido := make(chan string)
	lento := make(chan string)
	go func() { time.Sleep(100 * time.Millisecond); rapido <- "réplica A" }()
	go func() { time.Sleep(300 * time.Millisecond); lento <- "réplica B" }()
	select { // gana el primero que llegue
	case r := <-rapido:
		fmt.Println("ganó", r)
	case r := <-lento:
		fmt.Println("ganó", r)
	}
}
---
$ go run main.go
ganó réplica A
[codigo de salida: 0]
--- b_select.rs
use std::time::Duration;
use tokio::time::sleep;

async fn replica(nombre: &str, ms: u64) -> &str {
    sleep(Duration::from_millis(ms)).await;
    nombre
}

#[tokio::main]
async fn main() {
    tokio::select! { // gana el primero que termine; el otro futuro se suelta (y se cancela)
        r = replica("réplica A", 100) => println!("ganó {r}"),
        r = replica("réplica B", 300) => println!("ganó {r}"),
    }
}
---
$ cargo run
ganó réplica A
[codigo de salida: 0]
```

## parte6/06_estado_compartido

`bash parte6/06_estado_compartido/demo.sh` · código de salida `0` · 2026-12-04 13:10:04Z

```
--- a_contador.go
package main

import (
	"fmt"
	"sync"
)

type Visitas struct {
	mu     sync.Mutex
	porRuta map[string]int
}

func (v *Visitas) Sumar(ruta string) {
	v.mu.Lock()
	defer v.mu.Unlock()
	v.porRuta[ruta]++
}

func main() {
	v := &Visitas{porRuta: map[string]int{}}
	var wg sync.WaitGroup
	for i := range 1000 {
		wg.Go(func() {
			if i%2 == 0 {
				v.Sumar("/")
			} else {
				v.Sumar("/api")
			}
		})
	}
	wg.Wait()
	fmt.Println(v.porRuta)
}
---
$ go run main.go
map[/:500 /api:500]
[codigo de salida: 0]
--- a_contador.rs
use std::collections::HashMap;
use std::sync::{Arc, Mutex};

#[tokio::main]
async fn main() {
    // Arc: varios dueños entre hilos. Mutex: el candado. Y los datos van DENTRO del Mutex.
    let visitas = Arc::new(Mutex::new(HashMap::new()));
    let mut tareas = Vec::new();
    for i in 0..1000 {
        let visitas = Arc::clone(&visitas);
        tareas.push(tokio::spawn(async move {
            let ruta = if i % 2 == 0 { "/" } else { "/api" };
            *visitas.lock().unwrap().entry(ruta).or_insert(0) += 1; // el candado se suelta solo
        }));
    }
    for t in tareas {
        t.await.unwrap();
    }
    let mut v: Vec<_> = visitas.lock().unwrap().clone().into_iter().collect();
    v.sort();
    println!("{:?}", v);
}
---
$ cargo run
[("/", 500), ("/api", 500)]
[codigo de salida: 0]
--- b_con_rc.rs
use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

#[tokio::main]
async fn main() {
    let visitas = Rc::new(RefCell::new(HashMap::new())); // Rc: el contador de la parte 1, para un solo hilo
    let v = Rc::clone(&visitas);
    tokio::spawn(async move {
        *v.borrow_mut().entry("/").or_insert(0) += 1;
    })
    .await
    .unwrap();
    println!("{:?}", visitas.borrow());
}
---
$ cargo run
error: future cannot be sent between threads safely
   --> src/main.rs:9:5
    |
  9 | /     tokio::spawn(async move {
 10 | |         *v.borrow_mut().entry("/").or_insert(0) += 1;
 11 | |     })
    | |______^ future created by async block is not `Send`
    |
    = help: within `{async block@src/main.rs:9:18: 9:28}`, the trait `Send` is not implemented for `Rc<RefCell<HashMap<&str, i32>>>`
note: captured value is not `Send`
   --> src/main.rs:10:10
    |
 10 |         *v.borrow_mut().entry("/").or_insert(0) += 1;
    |          ^ has type `Rc<RefCell<HashMap<&str, i32>>>` which is not `Send`
note: required by a bound in `tokio::spawn`
   --> /cache/cargo/registry/src/index.crates.io-1949cf8c6b5b557f/tokio-1.54.1/src/task/spawn.rs:176:21
    |
174 |     pub fn spawn<F>(future: F) -> JoinHandle<F::Output>
    |            ----- required by a bound in this function
175 |     where
176 |         F: Future + Send + 'static,
    |                     ^^^^ required by this bound in `spawn`

error: could not compile `ejemplo` (bin "ejemplo") due to 1 previous error
[codigo de salida: 101]
```
## parte7/01_proyecto_nuevo

`bash parte7/01_proyecto_nuevo/demo.sh` · código de salida `0` · 2026-12-04 13:13:21Z

```
# Go
$ mkdir numeros && cd numeros && go mod init ejemplo.com/numeros
go: creating new go.mod: module ejemplo.com/numeros
$ cat numeros/go.mod
module ejemplo.com/numeros

go 1.27.4
# Rust
$ cargo new numeros-rs
    Creating binary (application) `numeros-rs` package
note: see more `Cargo.toml` keys and their definitions at https://doc.rust-lang.org/cargo/reference/manifest.html
$ find numeros-rs -type f -not -path "*/.git/*" | sort
numeros-rs/.gitignore
numeros-rs/Cargo.toml
numeros-rs/src/main.rs
$ ls -d numeros-rs/.git
numeros-rs/.git
$ cat numeros-rs/Cargo.toml
[package]
name = "numeros-rs"
version = "0.1.0"
edition = "2024"

[dependencies]
$ cd numeros-rs && cargo run -q
Hello, world!
```

## parte7/02_dependencias

`bash parte7/02_dependencias/demo.sh` · código de salida `0` · 2026-12-04 13:15:03Z

```
# Go: go get agrega la dependencia a go.mod y sus sumas a go.sum
$ mkdir ids && cd ids && go mod init ejemplo.com/ids >/dev/null 2>&1 && go get github.com/google/uuid@v1.6.0
go: added github.com/google/uuid v1.6.0
$ cat ids/go.mod
module ejemplo.com/ids

go 1.27.4

require github.com/google/uuid v1.6.0 // indirect
$ wc -l < ids/go.sum
2
# Rust: cargo add la agrega a Cargo.toml; Cargo.lock fija la versión exacta
$ cargo new -q ids-rs && cd ids-rs && cargo add uuid@1 --features v4
    Updating crates.io index
      Adding uuid v1 to dependencies
             Features as of v1.0.0:
             + private_getrandom
             + rng
             + std
             + v4
             - arbitrary
             - fast-rng
             - js
             - macro-diagnostics
             - md5
             - private_atomic
             - private_md-5
             - private_rand
             - private_sha1_smol
             - private_uuid-macro-internal
             - serde
             - sha1
             - slog
             - v1
             - v3
             - v5
             - zerocopy
    Updating crates.io index
     Locking 21 packages to highest Rust 1.99.1 compatible versions
$ sed -n "/dependencies/,\$p" ids-rs/Cargo.toml
[dependencies]
uuid = { version = "1", features = ["v4"] }
$ cd ids-rs && cargo generate-lockfile -q && grep -A1 "name = \"uuid\"" Cargo.lock
name = "uuid"
version = "1.29.3"
$ grep -c "name = " ids-rs/Cargo.lock
22
# quién trae a quién
$ cd ids && go mod graph
ejemplo.com/ids github.com/google/uuid@v1.6.0
ejemplo.com/ids go@1.27.4
go@1.27.4 toolchain@go1.27.4
$ cd ids-rs && cargo tree
 Downloading crates ...
  Downloaded uuid v1.29.3
  Downloaded getrandom v0.4.3
ids-rs v0.1.0 (/tmp/t7/ids-rs)
└── uuid v1.29.3
    └── getrandom v0.4.3
        ├── cfg-if v1.0.5
        └── libc v0.2.191
```

## parte7/03_vet_clippy_fmt

`bash parte7/03_vet_clippy_fmt/demo.sh` · código de salida `0` · 2026-12-04 13:13:21Z

```
--- vet.go
package main

import "fmt"

func main() {
	nombre, edad := "Ana", 30
	fmt.Printf("%s tiene %d años\n", edad, nombre) // los argumentos al revés: compila
	x := 5
	x = x // asignarse a sí mismo
	fmt.Println(x)
}
---
$ go run main.go
%!s(int=30) tiene %!d(string=Ana) años
5
[codigo de salida: 0]
$ go vet .
main.go:9:2: self-assignment of x
main.go:7:14: fmt.Printf format %s has arg edad of wrong type int
[codigo de salida: 1]
--- clippy.rs
fn main() {
    let v = vec![1, 2, 3];
    let mut suma = 0;
    for i in 0..v.len() { // un índice que no hace falta
        suma += v[i];
    }
    let activo = true;
    if activo == true { // comparar un bool con true
        println!("suma {}", suma);
    }
    let texto = String::from("hola");
    println!("{}", texto.len() == 0); // existe is_empty()
}
---
$ cargo clippy
warning: the loop variable `i` is only used to index `v`
 --> src/main.rs:4:14
  = help: for further information visit https://rust-lang.github.io/rust-clippy/rust-1.99.0/index.html#needless_range_loop
warning: equality checks against true are unnecessary
 --> src/main.rs:8:8
  = help: for further information visit https://rust-lang.github.io/rust-clippy/rust-1.99.0/index.html#bool_comparison
warning: length comparison to zero
  --> src/main.rs:12:20
   = help: for further information visit https://rust-lang.github.io/rust-clippy/rust-1.99.0/index.html#len_zero
warning: useless use of `vec!`
 --> src/main.rs:2:13
  = help: for further information visit https://rust-lang.github.io/rust-clippy/rust-1.99.0/index.html#useless_vec

--- feo.go
package main
import "fmt"
func sumar(a int,b int) int{ return a+b }
func main(){ fmt.Println(sumar(1,2)) }
---
$ gofmt -d main.go
@@ -1,4 +1,6 @@
 package main
+
 import "fmt"
-func sumar(a int,b int) int{ return a+b }
-func main(){ fmt.Println(sumar(1,2)) }
+
+func sumar(a int, b int) int { return a + b }
+func main()                  { fmt.Println(sumar(1, 2)) }
--- feo.rs
fn   sumar(a:i32,b :i32)->i32{a+b}
fn main(){ println!("{}",sumar(1,2)); }
---
$ cargo fmt --check
-fn   sumar(a:i32,b :i32)->i32{a+b}
-fn main(){ println!("{}",sumar(1,2)); }
+fn sumar(a: i32, b: i32) -> i32 {
+    a + b
+}
+fn main() {
+    println!("{}", sumar(1, 2));
+}
 
[codigo de salida: 1]
```

## parte7/04_tests

`bash parte7/04_tests/demo.sh` · código de salida `0` · 2026-12-04 13:15:03Z

```
--- go/numeros_test.go
package numeros

import "testing"

func TestPromedio(t *testing.T) {
	casos := []struct {
		nombre string
		v      []float64
		quiero float64
		ok     bool
	}{
		{"tres", []float64{1, 2, 3}, 2, true},
		{"uno", []float64{5}, 5, true},
		{"vacío", nil, 0, false},
	}
	for _, c := range casos {
		t.Run(c.nombre, func(t *testing.T) {
			got, ok := Promedio(c.v)
			if got != c.quiero || ok != c.ok {
				t.Errorf("Promedio(%v) = %v, %v; quiero %v, %v", c.v, got, ok, c.quiero, c.ok)
			}
		})
	}
}
---
--- rust/src/lib.rs
/// Devuelve el promedio de `v`, o `None` si está vacío.
pub fn promedio(v: &[f64]) -> Option<f64> {
    if v.is_empty() {
        return None;
    }
    Some(v.iter().sum::<f64>() / v.len() as f64)
}

#[cfg(test)] // este módulo solo se compila con cargo test
mod tests {
    use super::*;

    #[test]
    fn casos() {
        let casos: &[(&str, &[f64], Option<f64>)] = &[
            ("tres", &[1.0, 2.0, 3.0], Some(2.0)),
            ("uno", &[5.0], Some(5.0)),
            ("vacío", &[], None),
        ];
        for (nombre, v, quiero) in casos {
            assert_eq!(promedio(v), *quiero, "caso {nombre}");
        }
    }

    #[test]
    fn negativos() {
        assert_eq!(promedio(&[-1.0, 1.0]), Some(0.0));
    }
}
---
$ cd numeros && go test -v ./...
=== RUN   TestPromedio
=== RUN   TestPromedio/tres
=== RUN   TestPromedio/uno
=== RUN   TestPromedio/vacío
--- PASS: TestPromedio (0.00s)
    --- PASS: TestPromedio/tres (0.00s)
    --- PASS: TestPromedio/uno (0.00s)
    --- PASS: TestPromedio/vacío (0.00s)
PASS
ok  	ejemplo.com/numeros	(cached)
$ cd numeros-rs && cargo test -q 2>&1

running 2 tests
..
test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s


running 0 tests

test result: ok. 0 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

# agrego un caso que falla a propósito: el promedio de 1 y 2 no es 1
$ cd numeros && go test ./...
--- FAIL: TestPromedio (0.00s)
    --- FAIL: TestPromedio/falla (0.00s)
        numeros_test.go:21: Promedio([1 2]) = 1.5, true; quiero 1, true
FAIL
FAIL	ejemplo.com/numeros	0.001s
FAIL
$ cd numeros-rs && cargo test -q 2>&1

running 2 tests
. 1/2
tests::casos --- FAILED

failures:

---- tests::casos stdout ----

thread 'tests::casos' (317) panicked at src/lib.rs:22:13:
assertion `left == right` failed: caso falla
  left: Some(1.5)
 right: Some(1.0)
note: run with `RUST_BACKTRACE=1` environment variable to display a backtrace


failures:
    tests::casos

test result: FAILED. 1 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

error: test failed, to rerun pass `--lib`
```

## parte7/05_ejemplos_y_doc_tests

`bash parte7/05_ejemplos_y_doc_tests/demo.sh` · código de salida `0` · 2026-12-04 13:15:03Z

```
--- go/example_test.go
package numeros_test

import (
	"fmt"

	"ejemplo.com/numeros"
)

// Un Example es documentación Y prueba: go test compara lo que imprime con el comentario Output.
func ExamplePromedio() {
	p, ok := numeros.Promedio([]float64{1, 2, 3, 4})
	fmt.Println(p, ok)
	// Output: 2.5 true
}
---
--- rust/src/lib.rs
/// Devuelve el promedio de `v`, o `None` si está vacío.
///
/// El bloque de abajo es documentación Y prueba: cargo test lo compila y lo ejecuta.
///
/// ```
/// let p = numeros::promedio(&[1.0, 2.0, 3.0, 4.0]);
/// assert_eq!(p, Some(2.5));
/// assert_eq!(numeros::promedio(&[]), None);
/// ```
pub fn promedio(v: &[f64]) -> Option<f64> {
    if v.is_empty() {
        return None;
    }
    Some(v.iter().sum::<f64>() / v.len() as f64)
}
---
$ cd numeros && go test -v -run Example ./...
=== RUN   ExamplePromedio
--- PASS: ExamplePromedio (0.00s)
PASS
ok  	ejemplo.com/numeros	(cached)
$ cd numeros-rs && cargo test -q --doc 2>&1

running 1 test
.
test result: ok. 1 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s

all doctests ran in 0.09s; merged doctests compilation took 0.09s
# cambio la documentación para que mienta: 2.5 pasa a ser 3
$ cd numeros && go test -run Example ./...
--- FAIL: ExamplePromedio (0.00s)
got:
2.5 true
want:
3 true
FAIL
FAIL	ejemplo.com/numeros	0.001s
FAIL
$ cd numeros-rs && cargo test -q --doc 2>&1 | grep -E "left|right|FAILED|test result|panicked"
src/lib.rs - promedio (line 5) --- FAILED
thread 'main' (517) panicked at /tmp/rustdoctest6XNeVM/doctest_bundle_2024.rs:7:1:
assertion `left == right` failed
  left: Some(2.5)
 right: Some(3.0)
test result: FAILED. 0 passed; 1 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
# y la documentación, desde la terminal
$ cd numeros && go doc . Promedio
package numeros // import "ejemplo.com/numeros"

func Promedio(v []float64) (float64, bool)
    Promedio devuelve el promedio de v, y false si v está vacío.

$ cd numeros-rs && cargo doc -q --no-deps && ls target/doc/numeros/
all.html
fn.promedio.html
index.html
sidebar-items.js
```

## parte7/06_build_tags_y_features

`bash parte7/06_build_tags_y_features/demo.sh` · código de salida `0` · 2026-12-04 13:13:48Z

```
--- go/memoria.go
//go:build !postgres

package main

func almacen() string { return "en memoria" }
---
--- go/postgres.go
//go:build postgres

package main

func almacen() string { return "postgres" }
---
--- rust/Cargo.toml
[package]
name = "app"
version = "0.1.0"
edition = "2024"

[features]
default = []
postgres = [] # en un proyecto real: postgres = ["dep:sqlx"], y la dependencia solo se baja si la pides

[dependencies]
---
--- rust/src/main.rs
#[cfg(not(feature = "postgres"))]
fn almacen() -> &'static str {
    "en memoria"
}

#[cfg(feature = "postgres")]
fn almacen() -> &'static str {
    "postgres"
}

fn main() {
    println!("almacenamiento: {}", almacen());
}
---
$ cd app && go run .
almacenamiento: en memoria
$ cd app && go run -tags postgres .
almacenamiento: postgres
$ cd app-rs && cargo run -q
almacenamiento: en memoria
$ cd app-rs && cargo run -q --features postgres
almacenamiento: postgres
# compilar para otra plataforma
$ cd app && GOOS=windows GOARCH=amd64 go build -o app.exe . && file app.exe | cut -d, -f1
app.exe: PE32+ executable for MS Windows 10.00 (console)
$ cd app-rs && cargo build -q --release --target x86_64-pc-windows-gnu 2>&1 | head -3
error[E0463]: can't find crate for `std`
  |
  = note: the `x86_64-pc-windows-gnu` target may not be installed
$ rustup target list --installed
wasm32-unknown-unknown
x86_64-unknown-linux-gnu
x86_64-unknown-linux-musl
$ cd app-rs && cargo build -q --release --target x86_64-unknown-linux-musl && file target/x86_64-unknown-linux-musl/release/app | tr , "\n" | grep -E "ELF|static"
target/x86_64-unknown-linux-musl/release/app: ELF 64-bit LSB pie executable
 static-pie linked
```
## parte8/01_proyecto_final

`bash parte8/01_proyecto_final/demo.sh` · código de salida `0` · 2026-12-04 13:18:01Z

```
# los logs de prueba: 8 archivos de 1.000.000 de líneas, siempre los mismos
$ cd generador && go run . ../logs 8 1000000
$ wc -l logs/*.log
  1000000 logs/1.log
  1000000 logs/2.log
  1000000 logs/3.log
  1000000 logs/4.log
  1000000 logs/5.log
  1000000 logs/6.log
  1000000 logs/7.log
  1000000 logs/8.log
  8000000 total
$ head -3 logs/1.log
10.0.3.243 GET /up 200 5ms
10.0.3.171 GET /api/reportes 404 300ms
10.0.3.123 GET / 200 9ms
$ du -sh logs
252M	logs
# compilar los dos
$ cd resumen-go && go build -o ../resumen-go-bin .
$ cd resumen-rs && cargo build -q --release && cp $CARGO_TARGET_DIR/release/resumen ../resumen-rs-bin
# los dos, con los mismos archivos
$ resumen-go logs/*.log
archivos: 8 · líneas: 8000000 · con error: 10664
primer error: logs/1.log: línea 1000: 2 campos, quiero 5
== por estado ==
200 7150823
404 558915
500 239777
201 39821
== rutas más lentas (ms promedio) ==
/api/reportes 272.0
/api/ventas 62.0
/api/productos 39.5
/ 14.0
/up 3.5
$ resumen-rs logs/*.log
archivos: 8 · líneas: 8000000 · con error: 10664
primer error: logs/1.log: línea 1000: 2 campos, quiero 5
== por estado ==
200 7150823
404 558915
500 239777
201 39821
== rutas más lentas (ms promedio) ==
/api/reportes 272.0
/api/ventas 62.0
/api/productos 39.5
/ 14.0
/up 3.5
$ diff <(resumen-go logs/*.log) <(resumen-rs logs/*.log) && echo "las dos salidas son idénticas"
las dos salidas son idénticas
# un archivo que no existe
$ resumen-go logs/1.log logs/no-existe.log; echo "[codigo de salida: $?]"
error: leyendo logs/no-existe.log: open logs/no-existe.log: no such file or directory
[codigo de salida: 1]
$ resumen-rs logs/1.log logs/no-existe.log; echo "[codigo de salida: $?]"
Error: leyendo logs/no-existe.log

Caused by:
    No such file or directory (os error 2)
[codigo de salida: 1]
# los tests
$ cd resumen-go && go test ./...
ok  	resumen	(cached)
$ cd resumen-rs && cargo test -q 2>&1 | grep "test result"
test result: ok. 2 passed; 0 failed; 0 ignored; 0 measured; 0 filtered out; finished in 0.00s
# tiempo y memoria, dos corridas
# corrida 1
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" resumen-go logs/*.log > /dev/null
0.31 s · 8448 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" resumen-rs logs/*.log > /dev/null
0.26 s · 2120 KB de memoria máxima
# corrida 2
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" resumen-go logs/*.log > /dev/null
0.29 s · 8460 KB de memoria máxima
$ /usr/bin/time -f "%e s · %M KB de memoria máxima" resumen-rs logs/*.log > /dev/null
0.28 s · 2236 KB de memoria máxima
# tamaño del binario y líneas de código (sin tests)
$ ls -l resumen-go.bin resumen-rs.bin | awk "{print \$5, \$9}"
2479595 resumen-go.bin
656656 resumen-rs.bin
$ cat resumen-go/linea.go resumen-go/resumen.go resumen-go/secciones.go resumen-go/main.go | grep -cv "^\s*$"
174
$ sed "/#\[cfg(test)\]/,\$d" resumen-rs/src/linea.rs | cat - resumen-rs/src/resumen.rs resumen-rs/src/secciones.rs resumen-rs/src/main.rs | grep -cv "^\s*$"
147
```
