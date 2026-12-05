use std::collections::HashMap;
use std::sync::{Arc, Mutex};

#[tokio::main]
async fn main() {
    // Arc: varios dueños entre hilos. Mutex: el candado. Y los datos van DENTRO del Mutex.
    let visitas = Arc::new(Mutex::new(HashMap::new()));
    let mut tareas = Vec::new();
    for i in 0..1000 {
        let visitas = Arc::clone(&visitas);
        tareas.push(tokio::spawn(async move {
            let ruta = if i % 2 == 0 { "/" } else { "/api" };
            *visitas.lock().unwrap().entry(ruta).or_insert(0) += 1; // el candado se suelta solo
        }));
    }
    for t in tareas {
        t.await.unwrap();
    }
    let mut v: Vec<_> = visitas.lock().unwrap().clone().into_iter().collect();
    v.sort();
    println!("{:?}", v);
}
