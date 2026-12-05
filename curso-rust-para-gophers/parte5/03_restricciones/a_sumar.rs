use std::ops::Add;

// No hay «conjuntos de tipos»: se pide lo que se usa. Que se pueda sumar, copiar y empezar en cero.
fn sumar<T: Add<Output = T> + Copy + Default>(v: &[T]) -> T {
    let mut total = T::default();
    for &x in v {
        total = total + x;
    }
    total
}

#[derive(Debug, Clone, Copy, Default)]
struct Pesos(f64); // un tipo propio, que envuelve un f64

fn main() {
    println!("{}", sumar(&[1, 2, 3]));
    println!("{}", sumar(&[0.5, 0.25]));
    println!("{:?}", sumar(&[Pesos(10.5), Pesos(20.0)]));
}
