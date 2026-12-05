use std::ops::Add;

fn sumar<T: Add<Output = T> + Copy + Default>(v: &[T]) -> T {
    let mut total = T::default();
    for &x in v {
        total = total + x;
    }
    total
}

#[derive(Debug, Clone, Copy, Default)]
struct Pesos(f64);

impl Add for Pesos { // ahora Pesos sabe sumarse: cumple la restricción
    type Output = Pesos;
    fn add(self, otro: Pesos) -> Pesos {
        Pesos(self.0 + otro.0)
    }
}

fn main() {
    println!("{:?}", sumar(&[Pesos(10.5), Pesos(20.0)]));
}
