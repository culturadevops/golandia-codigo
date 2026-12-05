//! corto: un acortador de enlaces. Parte 1 del curso: la CLI.
mod almacen;
mod enlace;

use almacen::{cargar, guardar, Enlace};
use anyhow::{bail, Context, Result};
use clap::{Parser, Subcommand};

/// Un acortador de enlaces
#[derive(Parser)]
#[command(name = "corto", after_help = "el archivo es $CORTO_ARCHIVO (por defecto, enlaces.json)")]
struct Cli {
    #[command(subcommand)]
    comando: Comando,
}

#[derive(Subcommand)]
enum Comando {
    /// Guarda la URL y escribe su código
    Agregar { url: String },
    /// Escribe todos los enlaces
    Listar,
    /// Escribe la URL de ese código
    Abrir { codigo: String },
}

fn main() {
    let cli = Cli::parse(); // si los argumentos están mal, clap escribe el uso y sale con código 2
    if let Err(e) = correr(cli) {
        eprintln!("error: {e:#}"); // el mismo formato que la versión de Go
        std::process::exit(1);
    }
}

fn correr(cli: Cli) -> Result<()> {
    let archivo = std::env::var("CORTO_ARCHIVO").unwrap_or_else(|_| "enlaces.json".into());
    let mut enlaces = cargar(&archivo).with_context(|| format!("leyendo {archivo}"))?;
    match cli.comando {
        Comando::Agregar { url } => {
            enlace::validar(&url)?;
            let c = enlace::codigo(&url);
            if enlaces.iter().any(|e| e.codigo == c) {
                println!("{c} (ya estaba)");
                return Ok(());
            }
            enlaces.push(Enlace { codigo: c.clone(), url });
            guardar(&archivo, &mut enlaces).with_context(|| format!("guardando {archivo}"))?;
            println!("{c}");
        }
        Comando::Listar => {
            for e in &enlaces {
                println!("{} {}", e.codigo, e.url);
            }
        }
        Comando::Abrir { codigo } => match enlaces.iter().find(|e| e.codigo == codigo) {
            Some(e) => println!("{}", e.url),
            None => bail!("no existe el código {codigo}"),
        },
    }
    Ok(())
}
