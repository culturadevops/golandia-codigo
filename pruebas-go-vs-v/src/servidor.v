// El servidor de «¿Go o V?» (golandia). Mismo contrato que toda la serie «¿Go o X? Lo medí»: /suma (CPU) y
// /trabajo (20.000 objetos, mapa, orden y JSON armado a mano), con el mismo resultado que el servidor de Go
// (recursos/pruebas-go-java-revancha/go/main.go). veb, el framework web de la librería estándar de V.
// Los hilos los decide HILOS (nr_workers de veb; por defecto, 1).
module main

import os
import strings
import time
import veb

const arranque = time.sys_mono_now()

struct Item {
	id     int
	nombre string
	valor  int
}

pub struct Context {
	veb.Context
}

pub struct App {}

fn num(ctx Context) int {
	return (ctx.query['n'] or { '0' }).int()
}

fn suma(n int) string {
	t0 := time.sys_mono_now()
	mut s := u64(0)
	for i := 1; i <= n; i++ {
		s += u64(i) * u64(i) % 1000003
	}
	ns := time.sys_mono_now() - t0
	return '{"lang":"v","n":${n},"suma":${s},"ns":${ns}}'
}

fn trabajo(n int) string {
	t0 := time.sys_mono_now()
	mut m := map[string]&Item{}
	for i in 0 .. n {
		it := &Item{
			id:     i
			nombre: 'item-${i}'
			valor:  (i * 7919) % 1000
		}
		m[it.nombre] = it
	}
	mut lista := []&Item{cap: m.len}
	mut total := 0
	for _, it in m {
		lista << it
		total += it.valor
	}
	lista.sort_with_compare(fn (a &&Item, b &&Item) int {
		x := *a
		y := *b
		if x.valor != y.valor {
			return if x.valor < y.valor { -1 } else { 1 }
		}
		return if x.id < y.id { -1 } else if x.id > y.id { 1 } else { 0 }
	})
	mut b := strings.new_builder(4096)
	b.write_string('{"lang":"v","n":${n},"total":${total},"primeros":[')
	for i := 0; i < 50 && i < lista.len; i++ {
		if i > 0 {
			b.write_u8(`,`)
		}
		it := lista[i]
		b.write_string('{"id":${it.id},"nombre":"${it.nombre}","valor":${it.valor}}')
	}
	b.write_string('],"ns":${time.sys_mono_now() - t0}}')
	return b.str()
}

@['/suma'; get]
pub fn (app &App) ruta_suma(mut ctx Context) veb.Result {
	return ctx.send_response_to_client('application/json', suma(num(ctx)))
}

@['/trabajo'; get]
pub fn (app &App) ruta_trabajo(mut ctx Context) veb.Result {
	return ctx.send_response_to_client('application/json', trabajo(num(ctx)))
}

fn main() {
	mut app := &App{}
	hilos := os.getenv_opt('HILOS') or { '1' }.int()
	eprintln('LISTO_EN_MS ${f64(time.sys_mono_now() - arranque) / 1000000.0} HILOS ${hilos}')
	veb.run_at[App, Context](mut app, host: '0.0.0.0', port: 8080, family: .ip, nr_workers: hilos,
		show_startup_message: false) or { panic(err) }
}
