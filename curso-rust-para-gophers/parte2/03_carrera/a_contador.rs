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
