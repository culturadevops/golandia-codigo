fn main() {
    let v = vec![1, 2, 3];
    let i = std::env::args().count() + 4; // 5, pero el compilador no lo sabe
    println!("{}", v[i]);
}
