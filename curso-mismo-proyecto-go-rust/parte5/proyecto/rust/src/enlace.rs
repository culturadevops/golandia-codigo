use thiserror::Error;

#[derive(Debug, Error, PartialEq)]
pub enum ErrorEnlace {
    #[error("URL inválida: {0}")]
    Invalida(String),
    #[error("la URL tiene que empezar por http:// o https://")]
    Esquema,
    #[error("la URL no tiene servidor")]
    SinHost,
}

const ALFABETO: &[u8] = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz";

/// 7 caracteres en base 62 a partir del hash FNV-1a de 64 bits de la URL.
/// El mismo algoritmo en Go y en Rust: la misma URL da el mismo código en los dos.
pub fn codigo(u: &str) -> String {
    let mut n: u64 = 0xcbf29ce484222325; // FNV-1a: base y primo de 64 bits
    for b in u.bytes() {
        n ^= b as u64;
        n = n.wrapping_mul(0x100000001b3);
    }
    let mut c = String::with_capacity(7);
    for _ in 0..7 {
        c.push(ALFABETO[(n % 62) as usize] as char);
        n /= 62;
    }
    c
}

/// Acepta solo URLs http o https con servidor.
pub fn validar(s: &str) -> Result<(), ErrorEnlace> {
    let u = url::Url::parse(s).map_err(|e| ErrorEnlace::Invalida(e.to_string()))?;
    if u.scheme() != "http" && u.scheme() != "https" {
        return Err(ErrorEnlace::Esquema);
    }
    if u.host_str().unwrap_or("").is_empty() {
        return Err(ErrorEnlace::SinHost);
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn codigo_estable() {
        let c = codigo("https://go.dev");
        assert_eq!(c.len(), 7);
        assert_eq!(c, codigo("https://go.dev"));
        assert_ne!(c, codigo("https://go.dev/"));
    }

    #[test]
    fn validar_urls() {
        assert_eq!(validar("https://go.dev"), Ok(()));
        assert_eq!(validar("ftp://go.dev"), Err(ErrorEnlace::Esquema));
        assert!(validar("https://").is_err());
    }
}
