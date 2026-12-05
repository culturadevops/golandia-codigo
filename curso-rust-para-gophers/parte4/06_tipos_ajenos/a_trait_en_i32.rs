trait Doble {
    fn doble(&self) -> Self;
}

impl Doble for i32 { // mi trait, en un tipo que no es mío: permitido
    fn doble(&self) -> i32 {
        self * 2
    }
}

fn main() {
    println!("{}", 21.doble());
}
