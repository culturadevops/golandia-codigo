fn main() {
    let puerto: u16 = "8080".parse().unwrap(); // unwrap: «si es un error, entra en pánico»
    println!("puerto {puerto}");
    let otro: u16 = "ochenta".parse().expect("el puerto tiene que ser un número");
    println!("puerto {otro}");
}
