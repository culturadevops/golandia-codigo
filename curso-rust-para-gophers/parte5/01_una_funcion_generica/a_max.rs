fn max<T: PartialOrd>(a: T, b: T) -> T {
    if a > b { a } else { b }
}

fn main() {
    println!("{} {} {}", max(3, 7), max(2.5, 1.5), max("go", "rust"));
}
