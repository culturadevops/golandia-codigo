use std::fs;

fn main() {
    fs::remove_file("no-existe.txt"); // ignoro el Result
    let n: i32 = "cuarenta".parse().unwrap_or(0); // si lo ignoro, tengo que decirlo
    println!("n = {n}");
}
