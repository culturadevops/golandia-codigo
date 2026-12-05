use std::cell::RefCell;
use std::collections::HashMap;
use std::rc::Rc;

#[tokio::main]
async fn main() {
    let visitas = Rc::new(RefCell::new(HashMap::new())); // Rc: el contador de la parte 1, para un solo hilo
    let v = Rc::clone(&visitas);
    tokio::spawn(async move {
        *v.borrow_mut().entry("/").or_insert(0) += 1;
    })
    .await
    .unwrap();
    println!("{:?}", visitas.borrow());
}
