trait Forma {
    fn area(&self) -> f64;
    fn nombre(&self) -> String;
    // Un método con cuerpo: lo heredan todos los que implementan Forma.
    fn describir(&self) -> String {
        format!("{} de área {:.2}", self.nombre(), self.area())
    }
}

struct Cuadrado {
    lado: f64,
}
struct Punto;

impl Forma for Cuadrado {
    fn area(&self) -> f64 {
        self.lado * self.lado
    }
    fn nombre(&self) -> String {
        "cuadrado".into()
    }
}

impl Forma for Punto {
    fn area(&self) -> f64 {
        0.0
    }
    fn nombre(&self) -> String {
        "punto".into()
    }
    fn describir(&self) -> String { // y el que quiera, lo cambia
        "un punto no tiene área".into()
    }
}

fn main() {
    println!("{}", Cuadrado { lado: 3.0 }.describir());
    println!("{}", Punto.describir());
}
