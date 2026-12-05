fn main() {
    let v = vec![1, 2, 3];
    let mut suma = 0;
    for i in 0..v.len() { // un índice que no hace falta
        suma += v[i];
    }
    let activo = true;
    if activo == true { // comparar un bool con true
        println!("suma {}", suma);
    }
    let texto = String::from("hola");
    println!("{}", texto.len() == 0); // existe is_empty()
}
