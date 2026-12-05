fn main() {
    let a = vec![String::from("Go"), String::from("Rust")];
    let b = a; // el vector se MUEVE: ahora el dueño es b
    println!("a: {:?}", a);
    println!("b: {:?}", b);
}
