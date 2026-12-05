use crate::linea::parsear;
use anyhow::{Context, Result};
use std::collections::HashMap;
use std::fs::File;
use std::io::{BufRead, BufReader};

/// Lo que sale de uno o varios archivos.
#[derive(Default)]
pub struct Resumen {
    pub lineas: usize,
    pub errores: usize,
    pub primer_error: Option<String>,
    pub por_estado: HashMap<u16, u64>,
    pub ms_por_ruta: HashMap<String, u64>,
    pub pet_por_ruta: HashMap<String, u64>,
}

pub fn leer_archivo(ruta: &str) -> Result<Resumen> {
    let f = File::open(ruta).with_context(|| format!("leyendo {ruta}"))?;
    let mut r = Resumen::default();
    for (i, linea) in BufReader::new(f).lines().enumerate() {
        let linea = linea.with_context(|| format!("leyendo {ruta}"))?;
        r.lineas += 1;
        match parsear(i + 1, &linea) {
            Ok(l) => {
                *r.por_estado.entry(l.estado).or_default() += 1;
                *r.ms_por_ruta.entry(l.ruta.to_string()).or_default() += l.ms as u64;
                *r.pet_por_ruta.entry(l.ruta.to_string()).or_default() += 1;
            }
            Err(e) => {
                if r.errores == 0 {
                    r.primer_error = Some(format!("{ruta}: {e}"));
                }
                r.errores += 1;
            }
        }
    }
    Ok(r)
}

impl Resumen {
    pub fn unir(&mut self, o: Resumen) { // se queda con o: ya no se usa después
        if self.primer_error.is_none() {
            self.primer_error = o.primer_error;
        }
        self.lineas += o.lineas;
        self.errores += o.errores;
        for (k, v) in o.por_estado {
            *self.por_estado.entry(k).or_default() += v;
        }
        for (k, v) in o.ms_por_ruta {
            *self.pet_por_ruta.entry(k.clone()).or_default() += o.pet_por_ruta[&k];
            *self.ms_por_ruta.entry(k).or_default() += v;
        }
    }
}

/// Genérico: mayor valor primero; si empatan, por clave.
pub fn ordenar_por_valor<K: Ord + Clone, V: PartialOrd + Copy>(m: &HashMap<K, V>) -> Vec<(K, V)> {
    let mut pares: Vec<(K, V)> = m.iter().map(|(k, v)| (k.clone(), *v)).collect();
    pares.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap().then_with(|| a.0.cmp(&b.0)));
    pares
}
