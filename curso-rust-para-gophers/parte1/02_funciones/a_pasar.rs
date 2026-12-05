fn contar(v: Vec<String>) -> usize {
    v.len()
} // aquí se libera el vector: la función era su dueña

fn main() {
    let lenguajes = vec![String::from("Go"), String::from("Rust"), String::from("Zig")];
    println!("hay {}", contar(lenguajes));
    println!("sigo usando: {:?}", lenguajes);
}
