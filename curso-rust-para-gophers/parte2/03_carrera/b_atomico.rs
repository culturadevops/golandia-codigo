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
