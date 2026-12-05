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
