trait Forma {
    fn area(&self) -> f64;
}
struct Circulo {
    radio: f64,
}
struct Cuadrado {
    lado: f64,
}
impl Forma for Circulo {
    fn area(&self) -> f64 {
        3.14159 * self.radio * self.radio
    }
}
impl Forma for Cuadrado {
    fn area(&self) -> f64 {
        self.lado * self.lado
    }
}

fn main() {
    let formas = vec![Circulo { radio: 1.0 }, Cuadrado { lado: 2.0 }];
    println!("{}", formas.len());
}
