use std::error::Error;
use std::fs;

// ? hace lo mismo que if err != nil { return err }: si hay error, la función lo devuelve ahí mismo.
fn leer_puerto(ruta: &str) -> Result<u16, Box<dyn Error>> {
    let datos = fs::read_to_string(ruta)?;
    let puerto = datos.trim().parse::<u16>()?;
    Ok(puerto)
}

fn main() {
    fs::write("bueno.txt", "8080\n").unwrap();
    fs::write("malo.txt", "ochenta\n").unwrap();
    for ruta in ["bueno.txt", "malo.txt", "no-existe.txt"] {
        match leer_puerto(ruta) {
            Ok(puerto) => println!("puerto: {puerto}"),
            Err(e) => println!("error: {e}"),
        }
    }
}
