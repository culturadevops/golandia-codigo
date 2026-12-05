use std::fs;

fn main() {
    let _ = fs::remove_file("no-existe.txt"); // «sé que puede fallar y no me importa»
    let n: i32 = "cuarenta".parse().unwrap_or(0);
    println!("n = {n}");
}
