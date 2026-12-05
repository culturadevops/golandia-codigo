fn mas_largo(a: &str, b: &str) -> &str {
    if a.len() >= b.len() { a } else { b }
}

fn main() {
    println!("{}", mas_largo("gopher", "ferris"));
}
