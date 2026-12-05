// Si las formas son un conjunto cerrado, en Rust lo normal es un enum: sin Box, sin tabla.
enum Forma {
    Circulo { radio: f64 },
    Cuadrado { lado: f64 },
    Triangulo { base: f64, alto: f64 }, // nueva: y el match la cubre
}

fn area(f: &Forma) -> f64 {
    match f {
        Forma::Circulo { radio } => 3.14159 * radio * radio,
        Forma::Cuadrado { lado } => lado * lado,
        Forma::Triangulo { base, alto } => base * alto / 2.0,
    }
}

fn main() {
    let formas = [
        Forma::Circulo { radio: 1.0 },
        Forma::Cuadrado { lado: 2.0 },
        Forma::Triangulo { base: 2.0, alto: 3.0 },
    ];
    for f in &formas {
        println!("{:.2}", area(f));
    }
}
