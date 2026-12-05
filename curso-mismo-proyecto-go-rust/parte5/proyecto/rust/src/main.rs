//! corto: un acortador de enlaces. Parte 3 del curso: la CLI, la API HTTP y el worker.
mod almacen;
mod api;
mod worker;
mod enlace;

use almacen::{cargar, guardar, Enlace};
use anyhow::{bail, Context, Result};
use clap::{Parser, Subcommand};

/// Un acortador de enlaces
#[derive(Parser)]
#[command(name = "corto", after_help = "el archivo es $CORTO_ARCHIVO (por defecto, enlaces.json); la API y el worker usan $REDIS_URL")]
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
    /// Levanta la API HTTP en $CORTO_PUERTO (por defecto, 8080)
    Servir,
    /// Cuenta las visitas que deja la API en la cola de Redis
    Worker,
}

fn main() {
    let cli = Cli::parse(); // si los argumentos están mal, clap escribe el uso y sale con código 2
    if let Err(e) = correr(cli) {
        eprintln!("error: {e:#}"); // el mismo formato que la versión de Go
        std::process::exit(1);
    }
}

/// Parte 5: el runtime de Tokio. Por defecto, el de varios hilos (como en la parte 3); con
/// $CORTO_TOKIO_UN_HILO=1, el de un solo hilo, donde todo corre en el mismo hilo y no hay saltos entre hilos.
fn runtime() -> std::io::Result<tokio::runtime::Runtime> {
    if std::env::var("CORTO_TOKIO_UN_HILO").as_deref() == Ok("1") {
        tokio::runtime::Builder::new_current_thread().enable_all().build()
    } else {
        tokio::runtime::Runtime::new()
    }
}

fn correr(cli: Cli) -> Result<()> {
    if let Comando::Servir = cli.comando {
        let puerto = std::env::var("CORTO_PUERTO").unwrap_or_else(|_| "8080".into());
        // la CLI es síncrona: el runtime de Tokio se arranca solo para servir
        return runtime()?.block_on(api::servir(&puerto));
    }
    if let Comando::Worker = cli.comando {
        return runtime()?.block_on(worker::trabajar());
    }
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
        Comando::Servir | Comando::Worker => unreachable!(),
    }
    Ok(())
}
