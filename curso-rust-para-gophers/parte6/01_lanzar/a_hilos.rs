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
