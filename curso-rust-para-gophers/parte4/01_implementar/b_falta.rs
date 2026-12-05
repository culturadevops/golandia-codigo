trait Forma {
    fn area(&self) -> f64;
}

struct Triangulo {
    base: f64,
    alto: f64,
}

impl Triangulo {
    fn superficie(&self) -> f64 { // un método propio, no el del trait
        self.base * self.alto / 2.0
    }
}

fn imprimir(f: &impl Forma) {
    println!("{}", f.area());
}

fn main() {
    let t = Triangulo { base: 2.0, alto: 3.0 };
    println!("{}", t.superficie());
    imprimir(&t);
}
