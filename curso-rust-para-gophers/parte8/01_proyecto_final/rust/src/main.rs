mod linea;
mod resumen;
mod secciones;

use resumen::{leer_archivo, Resumen};
use secciones::{MasLentas, PorEstado, Seccion};
use std::thread;

fn main() -> anyhow::Result<()> {
    let rutas: Vec<String> = std::env::args().skip(1).collect();
    // Un hilo por archivo: es trabajo de cálculo y de disco, no de esperar red (parte 6).
    let parciales = thread::scope(|s| {
        let hilos: Vec<_> = rutas.iter().map(|ruta| s.spawn(move || leer_archivo(ruta))).collect();
        hilos.into_iter().map(|h| h.join().unwrap()).collect::<anyhow::Result<Vec<_>>>()
    })?; // si un archivo falló, main devuelve ese error
    let mut total = Resumen::default();
    for p in parciales { // en el orden de los argumentos
        total.unir(p);
    }
    println!("archivos: {} · líneas: {} · con error: {}", rutas.len(), total.lineas, total.errores);
    println!("primer error: {}", total.primer_error.as_deref().unwrap_or(""));
    let secciones: Vec<Box<dyn Seccion>> = vec![Box::new(PorEstado), Box::new(MasLentas)];
    for s in &secciones {
        println!("== {} ==", s.titulo());
        for f in s.filas(&total) {
            println!("{f}");
        }
    }
    Ok(())
}
