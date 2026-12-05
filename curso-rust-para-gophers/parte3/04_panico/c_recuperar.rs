use std::panic;

fn main() {
    let r = panic::catch_unwind(|| {
        let v = vec![1, 2, 3];
        v[std::env::args().count() + 4]
    });
    println!("¿hubo pánico? {}", r.is_err());
    println!("el programa sigue");
}
