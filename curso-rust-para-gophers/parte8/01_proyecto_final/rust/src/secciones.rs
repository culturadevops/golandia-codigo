use crate::resumen::{ordenar_por_valor, Resumen};
use std::collections::HashMap;

/// Una parte del informe. Cada una sabe su título y sus filas.
pub trait Seccion {
    fn titulo(&self) -> &str;
    fn filas(&self, r: &Resumen) -> Vec<String>;
}

pub struct PorEstado;
pub struct MasLentas;

impl Seccion for PorEstado {
    fn titulo(&self) -> &str {
        "por estado"
    }
    fn filas(&self, r: &Resumen) -> Vec<String> {
        ordenar_por_valor(&r.por_estado).iter().map(|(k, v)| format!("{k} {v}")).collect()
    }
}

impl Seccion for MasLentas {
    fn titulo(&self) -> &str {
        "rutas más lentas (ms promedio)"
    }
    fn filas(&self, r: &Resumen) -> Vec<String> {
        let prom: HashMap<&String, f64> = r
            .ms_por_ruta
            .iter()
            .map(|(ruta, ms)| (ruta, *ms as f64 / r.pet_por_ruta[ruta] as f64))
            .collect();
        ordenar_por_valor(&prom).iter().map(|(k, v)| format!("{k} {v:.1}")).collect()
    }
}
