/// Devuelve el promedio de `v`, o `None` si está vacío.
pub fn promedio(v: &[f64]) -> Option<f64> {
    if v.is_empty() {
        return None;
    }
    Some(v.iter().sum::<f64>() / v.len() as f64)
}

#[cfg(test)] // este módulo solo se compila con cargo test
mod tests {
    use super::*;

    #[test]
    fn casos() {
        let casos: &[(&str, &[f64], Option<f64>)] = &[
            ("tres", &[1.0, 2.0, 3.0], Some(2.0)),
            ("uno", &[5.0], Some(5.0)),
            ("vacío", &[], None),
        ];
        for (nombre, v, quiero) in casos {
            assert_eq!(promedio(v), *quiero, "caso {nombre}");
        }
    }

    #[test]
    fn negativos() {
        assert_eq!(promedio(&[-1.0, 1.0]), Some(0.0));
    }
}
