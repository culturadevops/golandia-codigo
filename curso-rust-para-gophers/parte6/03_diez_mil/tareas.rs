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
