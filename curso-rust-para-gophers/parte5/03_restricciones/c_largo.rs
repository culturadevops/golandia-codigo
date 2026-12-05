// Const generics: N es un número que se conoce al compilar, y es parte del tipo.
fn suma<const N: usize>(a: [i32; N]) -> i32 {
    a.iter().sum()
}

fn primeros<const N: usize>(v: &[u8]) -> [u8; N] {
    v[..N].try_into().unwrap()
}

fn main() {
    println!("{} {}", suma([1, 2, 3]), suma([10; 5]));
    let cabecera: [u8; 4] = primeros(b"GOLANDIA");
    println!("{:?} {}", cabecera, std::str::from_utf8(&cabecera).unwrap());
}
