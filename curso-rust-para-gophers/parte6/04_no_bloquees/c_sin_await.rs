async fn guardar() {
    println!("guardado");
}

#[tokio::main]
async fn main() {
    guardar(); // sin .await: el futuro se crea y se tira; no se ejecuta
    println!("fin de main");
}
