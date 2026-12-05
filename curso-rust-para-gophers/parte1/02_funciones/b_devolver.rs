// Arreglo 1: la función devuelve lo que recibió (devuelve la propiedad).
fn contar(v: Vec<String>) -> (usize, Vec<String>) {
    (v.len(), v)
}

// Arreglo 2: la función solo lo pide prestado (&). Es lo normal; lo vemos en la parte 2.
fn contar_prestado(v: &Vec<String>) -> usize {
    v.len()
}

fn main() {
    let lenguajes = vec![String::from("Go"), String::from("Rust"), String::from("Zig")];
    let (n, lenguajes) = contar(lenguajes);
    println!("hay {n}");
    println!("hay {}", contar_prestado(&lenguajes));
    println!("sigo usando: {:?}", lenguajes);
}
