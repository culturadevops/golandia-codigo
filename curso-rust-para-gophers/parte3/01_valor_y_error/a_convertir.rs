fn main() {
    for texto in ["42", "cuarenta"] {
        match texto.parse::<i32>() {
            Ok(n) => println!("número: {n}"),
            Err(e) => println!("error: {e}"),
        }
    }
}
