use serde::{Deserialize, Serialize};
use std::{fs, io::ErrorKind};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Enlace {
    pub codigo: String,
    pub url: String,
}

/// Lee el archivo de enlaces. Si no existe, es una lista vacía.
pub fn cargar(ruta: &str) -> anyhow::Result<Vec<Enlace>> {
    match fs::read_to_string(ruta) {
        Ok(datos) => Ok(serde_json::from_str(&datos)?),
        Err(e) if e.kind() == ErrorKind::NotFound => Ok(Vec::new()),
        Err(e) => Err(e.into()),
    }
}

/// Escribe los enlaces ordenados por código, con sangría de dos espacios (igual que el de Go).
pub fn guardar(ruta: &str, enlaces: &mut [Enlace]) -> anyhow::Result<()> {
    enlaces.sort_by(|a, b| a.codigo.cmp(&b.codigo));
    let mut json = serde_json::to_string_pretty(enlaces)?;
    json.push('\n');
    fs::write(ruta, json)?;
    Ok(())
}
