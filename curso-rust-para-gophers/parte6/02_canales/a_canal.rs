use tokio::sync::mpsc;

#[tokio::main]
async fn main() {
    let (tx, mut rx) = mpsc::channel::<u32>(16);
    for p in 0..4 { // cuatro productores, cada uno con su copia del emisor
        let tx = tx.clone();
        tokio::spawn(async move {
            for i in 1..=25 {
                tx.send(p * 25 + i).await.unwrap();
            }
        }); // aquí se suelta esta copia de tx
    }
    drop(tx); // suelto el original: cuando no queda ningún emisor, el canal se cierra solo

    let (mut suma, mut n) = (0, 0);
    while let Some(x) = rx.recv().await { // None cuando el canal se cierra
        suma += x;
        n += 1;
    }
    println!("recibí {n} números, suma {suma}");
}
