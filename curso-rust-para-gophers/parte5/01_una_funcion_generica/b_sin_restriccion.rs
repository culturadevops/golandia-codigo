fn max<T>(a: T, b: T) -> T { // sin restricción: no sé compararlos
    if a > b { a } else { b }
}

fn main() {
    println!("{}", max(3, 7));
}
