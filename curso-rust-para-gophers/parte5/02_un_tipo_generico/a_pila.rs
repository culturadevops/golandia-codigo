struct Pila<T> {
    items: Vec<T>,
}

impl<T> Pila<T> {
    fn new() -> Self {
        Pila { items: Vec::new() }
    }
    fn push(&mut self, x: T) {
        self.items.push(x);
    }
    fn pop(&mut self) -> Option<T> { // no hace falta un «valor cero»: None
        self.items.pop()
    }
}

fn main() {
    let mut p = Pila::new(); // T se deduce del primer push
    p.push("go");
    p.push("rust");
    while let Some(x) = p.pop() {
        println!("saco {x}");
    }
    println!("vacía: {:?}", p.pop());
}
