use anyhow::{Context, Result};
use std::fs;

// Con anyhow, .with_context() es el fmt.Errorf("...: %w", err) de Go.
fn leer_puerto(ruta: &str) -> Result<u16> {
    let datos = fs::read_to_string(ruta).with_context(|| format!("leyendo {ruta}"))?;
    let puerto = datos
        .trim()
        .parse::<u16>()
        .with_context(|| format!("el puerto de {ruta}"))?;
    Ok(puerto)
}

fn main() -> Result<()> {
    fs::write("bueno.txt", "8080\n")?;
    fs::write("malo.txt", "ochenta\n")?;
    for ruta in ["bueno.txt", "malo.txt"] {
        match leer_puerto(ruta) {
            Ok(puerto) => println!("puerto: {puerto}"),
            Err(e) => println!("error: {e:#}"),
        }
    }
    let puerto = leer_puerto("no-existe.txt")?; // main devuelve el error: código de salida 1
    println!("nunca llego aquí: {puerto}");
    Ok(())
}
