trait Forma {
    fn area(&self) -> f64;
}

struct Circulo {
    radio: f64,
}
struct Rectangulo {
    ancho: f64,
    alto: f64,
}

// En Rust se dice explícitamente: impl Forma for ...
impl Forma for Circulo {
    fn area(&self) -> f64 {
        3.14159 * self.radio * self.radio
    }
}
impl Forma for Rectangulo {
    fn area(&self) -> f64 {
        self.ancho * self.alto
    }
}

fn imprimir(f: &impl Forma) {
    println!("{}: {:.2}", std::any::type_name_of_val(f), f.area());
}

fn main() {
    imprimir(&Circulo { radio: 1.0 });
    imprimir(&Rectangulo { ancho: 2.0, alto: 3.0 });
}
