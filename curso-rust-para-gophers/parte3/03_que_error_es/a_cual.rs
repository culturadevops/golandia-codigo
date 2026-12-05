use std::{fs, io, num::ParseIntError};
use thiserror::Error;

// Todos los errores posibles, en un enum. thiserror escribe el Display y el source por ti.
#[derive(Debug, Error)]
enum ErrorPuerto {
    #[error("leyendo {0}")]
    Leer(String, #[source] io::Error),
    #[error("el puerto de {0}")]
    NoEsNumero(String, #[source] ParseIntError),
    #[error("el puerto {0} está fuera de rango")]
    FueraDeRango(u16),
}

fn leer_puerto(ruta: &str) -> Result<u16, ErrorPuerto> {
    let datos = fs::read_to_string(ruta).map_err(|e| ErrorPuerto::Leer(ruta.into(), e))?;
    let p: u16 = datos.trim().parse().map_err(|e| ErrorPuerto::NoEsNumero(ruta.into(), e))?;
    if p < 1024 {
        return Err(ErrorPuerto::FueraDeRango(p));
    }
    Ok(p)
}

fn main() {
    fs::write("bueno.txt", "8080\n").unwrap();
    fs::write("bajo.txt", "80\n").unwrap();
    fs::write("malo.txt", "ochenta\n").unwrap();
    for ruta in ["bueno.txt", "bajo.txt", "malo.txt", "no-existe.txt"] {
        match leer_puerto(ruta) {
            Ok(p) => println!("{ruta} -> puerto {p}"),
            Err(ErrorPuerto::Leer(_, e)) if e.kind() == io::ErrorKind::NotFound => {
                println!("{ruta} -> no existe: uso el 8080")
            }
            Err(ErrorPuerto::FueraDeRango(p)) => println!("{ruta} -> puerto reservado: {p}"),
            Err(e) => println!("{ruta} -> otro error: {e}"),
        }
    }
}
