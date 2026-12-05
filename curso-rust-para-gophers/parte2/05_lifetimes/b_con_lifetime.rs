// 'a: el resultado vive lo que viva el MÁS CORTO de los dos argumentos.
fn mas_largo<'a>(a: &'a str, b: &'a str) -> &'a str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    println!("{}", mas_largo("gopher", "ferris el cangrejo"));
}
