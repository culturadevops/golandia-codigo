#[derive(Debug)]
struct Punto {
    x: i32,
    y: i32,
}

fn main() {
    println!("{}", Punto { x: 3, y: 4 }); // {} pide Display, y Punto solo tiene Debug
}
