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
