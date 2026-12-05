fn main() {
    let a = vec![String::from("Go"), String::from("Rust")];
    let mut b = a.clone(); // copia de verdad, y se escribe
    b[0] = String::from("Zig");
    println!("a: {:?}", a);
    println!("b: {:?}", b);
}
