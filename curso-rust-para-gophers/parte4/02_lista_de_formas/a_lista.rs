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
    // dyn Forma: «alguna Forma», como una interfaz de Go. Box: el dueño, en el heap.
    let formas: Vec<Box<dyn Forma>> = vec![
        Box::new(Circulo { radio: 1.0 }),
        Box::new(Cuadrado { lado: 2.0 }),
        Box::new(Circulo { radio: 0.5 }),
    ];
    let total: f64 = formas.iter().map(|f| f.area()).sum();
    println!("{} formas, área total {:.2}", formas.len(), total);
    println!("un Box<dyn Forma> ocupa {} bytes: datos + tabla", size_of::<Box<dyn Forma>>());
    println!("un &Circulo ocupa {} bytes: solo el puntero", size_of::<&Circulo>());
}
