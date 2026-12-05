fn main() {
    let n = 42; // un i32 es Copy: asignarlo lo copia, no lo mueve
    let m = n;
    println!("n = {n}, m = {m}");

    let s = String::from("golandia"); // un String no es Copy
    let t = s;
    println!("t = {t}");
}
