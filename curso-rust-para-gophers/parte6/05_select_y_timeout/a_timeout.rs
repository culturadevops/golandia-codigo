use std::time::{Duration, Instant};
use tokio::time::{sleep, timeout};

async fn consulta(dura: Duration) -> &'static str {
    sleep(dura).await;
    "respuesta"
}

#[tokio::main]
async fn main() {
    for ms in [200, 2000] {
        let inicio = Instant::now();
        // timeout envuelve cualquier futuro. Si vence, el futuro se SUELTA: drop lo cancela.
        let r = timeout(Duration::from_millis(500), consulta(Duration::from_millis(ms))).await;
        println!("consulta de {ms}ms: {:?} ({:.1} s)", r, inicio.elapsed().as_secs_f64());
    }
}
