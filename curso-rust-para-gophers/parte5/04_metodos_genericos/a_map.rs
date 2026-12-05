struct Lista<T> {
    items: Vec<T>,
}

impl<T> Lista<T> {
    // T es de la lista; U es solo de este método.
    fn map<U>(self, f: impl Fn(T) -> U) -> Lista<U> {
        Lista { items: self.items.into_iter().map(f).collect() }
    }
}

fn main() {
    let nombres = Lista { items: vec!["go", "rust", "zig"] };
    let largos = Lista { items: nombres.items.clone() }.map(|s| s.len());
    let mayus = nombres.map(|s| s.to_uppercase());
    println!("{:?} {:?}", largos.items, mayus.items);
}
