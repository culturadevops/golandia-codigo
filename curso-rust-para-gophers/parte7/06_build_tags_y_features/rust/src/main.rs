#[cfg(not(feature = "postgres"))]
fn almacen() -> &'static str {
    "en memoria"
}

#[cfg(feature = "postgres")]
fn almacen() -> &'static str {
    "postgres"
}

fn main() {
    println!("almacenamiento: {}", almacen());
}
