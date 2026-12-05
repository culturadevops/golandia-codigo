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
