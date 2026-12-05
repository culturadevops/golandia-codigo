#[inline(never)]
fn max<T: PartialOrd>(a: T, b: T) -> T {
    if a > b { a } else { b }
}

#[derive(PartialEq, PartialOrd, Debug, Clone, Copy)]
struct Id(i64);

fn main() {
    println!("{} {:?} {}", max(3, 7), max(Id(1), Id(2)), max(4i64, 5i64));
    println!("{} {}", max(2.5, 1.5), max("go", "rust"));
}
