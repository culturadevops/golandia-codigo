#[derive(Debug)]
struct ErrValidacion {
    campo: &'static str,
}

// No hay nil: o Ok(()) o Err(algo). No existe «un error vacío que no está vacío».
fn validar(nombre: &str) -> Result<(), ErrValidacion> {
    if nombre.is_empty() {
        return Err(ErrValidacion { campo: "nombre" });
    }
    Ok(())
}

fn main() {
    println!("{:?}", validar("Ana"));
    println!("{:?}", validar(""));
    if let Err(e) = validar("") {
        println!("campo inválido: {}", e.campo);
    }
}
