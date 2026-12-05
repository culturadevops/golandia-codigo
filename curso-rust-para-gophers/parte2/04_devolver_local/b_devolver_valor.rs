struct Config {
    puerto: u16,
}

fn nueva() -> Config { // devuelvo el valor: el que llama es el nuevo dueño
    Config { puerto: 8080 }
}

fn nueva_en_heap() -> Box<Config> { // o en el heap, si es grande: Box es el dueño
    Box::new(Config { puerto: 9090 })
}

fn main() {
    let c = nueva();
    let h = nueva_en_heap();
    println!("puerto {} y {}", c.puerto, h.puerto);
}
