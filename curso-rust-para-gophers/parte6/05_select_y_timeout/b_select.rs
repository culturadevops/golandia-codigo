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
