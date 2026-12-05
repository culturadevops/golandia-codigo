/// Devuelve el promedio de `v`, o `None` si está vacío.
///
/// El bloque de abajo es documentación Y prueba: cargo test lo compila y lo ejecuta.
///
/// ```
/// let p = numeros::promedio(&[1.0, 2.0, 3.0, 4.0]);
/// assert_eq!(p, Some(2.5));
/// assert_eq!(numeros::promedio(&[]), None);
/// ```
pub fn promedio(v: &[f64]) -> Option<f64> {
    if v.is_empty() {
        return None;
    }
    Some(v.iter().sum::<f64>() / v.len() as f64)
}
