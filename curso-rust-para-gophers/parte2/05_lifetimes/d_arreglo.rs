fn mas_largo<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    let a = String::from("gopher");
    let resultado;
    {
        let b = String::from("ferris el cangrejo");
        resultado = mas_largo(&a, &b).to_string(); // una copia propia: ya no depende de b
    }
    println!("{resultado}");
}
