use thiserror::Error;

/// Una petición del log: «IP MÉTODO RUTA ESTADO DURACIÓNms».
#[derive(Debug, PartialEq)]
pub struct Linea<'a> {
    pub ip: &'a str, // prestado del texto de la línea: no se copia nada
    pub metodo: &'a str,
    pub ruta: &'a str,
    pub estado: u16,
    pub ms: u32,
}

/// Qué línea no se pudo leer y por qué.
#[derive(Debug, Error, PartialEq)]
#[error("línea {num}: {motivo}")]
pub struct ErrLinea {
    pub num: usize,
    pub motivo: String,
}

pub fn parsear(num: usize, s: &str) -> Result<Linea<'_>, ErrLinea> {
    let err = |motivo: String| ErrLinea { num, motivo };
    let c: Vec<&str> = s.split_whitespace().collect();
    let [ip, metodo, ruta, estado, ms] = c[..] else {
        return Err(err(format!("{} campos, quiero 5", c.len())));
    };
    let estado = estado.parse().map_err(|_| err(format!("estado no numérico: {estado}")))?;
    let ms = ms
        .trim_end_matches("ms")
        .parse()
        .map_err(|_| err(format!("duración no numérica: {ms}")))?;
    Ok(Linea { ip, metodo, ruta, estado, ms })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn linea_buena() {
        let l = parsear(1, "10.0.0.1 GET /api/ventas 200 42ms").unwrap();
        assert_eq!((l.ruta, l.estado, l.ms), ("/api/ventas", 200, 42));
    }

    #[test]
    fn lineas_malas() {
        let casos = [
            ("linea cortada", "2 campos, quiero 5"),
            ("10.0.0.1 GET /up OK 1ms", "estado no numérico: OK"),
            ("10.0.0.1 GET /up 200 rapido", "duración no numérica: rapido"),
        ];
        for (linea, motivo) in casos {
            assert_eq!(parsear(7, linea), Err(ErrLinea { num: 7, motivo: motivo.into() }));
        }
    }
}
