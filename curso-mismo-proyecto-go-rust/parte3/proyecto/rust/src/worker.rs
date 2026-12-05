use crate::api::{conectar_worker, Visita, CLAVE_COLA, CLAVE_CONTEO, CLAVE_FALLIDAS};
use anyhow::{bail, Result};
use redis::AsyncCommands;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::Arc;

/// Decide qué hacer con un trabajo. Es pura: se prueba sin Redis.
pub fn procesar(trabajo: &str) -> Result<String> {
    let v: Visita = serde_json::from_str(trabajo).map_err(|e| anyhow::anyhow!("trabajo ilegible: {e}"))?;
    if v.codigo.is_empty() {
        bail!("trabajo sin código");
    }
    Ok(v.codigo)
}

/// Saca visitas de la cola hasta recibir SIGTERM. La señal se mira ENTRE trabajos: si cancelara el futuro
/// del BRPOP a la mitad (con un select!), Redis podría haber sacado el trabajo y nadie lo contaría.
pub async fn trabajar() -> Result<()> {
    let mut con = conectar_worker().await?;
    let parar = Arc::new(AtomicBool::new(false));
    let p = parar.clone();
    tokio::spawn(async move {
        senal_worker().await;
        p.store(true, Ordering::Relaxed);
    });
    let (mut hechos, mut fallidos) = (0, 0);
    eprintln!("worker: esperando trabajos en {CLAVE_COLA}");
    while !parar.load(Ordering::Relaxed) {
        let res: Option<(String, String)> = con.brpop(CLAVE_COLA, 1.0).await?;
        let Some((_, trabajo)) = res else {
            continue; // un segundo sin trabajos: vuelvo a mirar la señal
        };
        match procesar(&trabajo) {
            Ok(codigo) => {
                con.hincr::<_, _, _, ()>(CLAVE_CONTEO, codigo, 1).await?;
                hechos += 1;
            }
            Err(_) => {
                con.lpush::<_, _, ()>(CLAVE_FALLIDAS, trabajo).await?; // para mirarlo a mano
                fallidos += 1;
            }
        }
    }
    eprintln!("worker: apagando: {hechos} procesados, {fallidos} fallidos");
    Ok(())
}

async fn senal_worker() {
    let mut term = tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate()).unwrap();
    tokio::select! {
        _ = tokio::signal::ctrl_c() => {},
        _ = term.recv() => {},
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn procesar_trabajos() {
        assert_eq!(procesar(r#"{"codigo":"ZRA12Rz"}"#).unwrap(), "ZRA12Rz");
        assert!(procesar(r#"{"codigo":""}"#).is_err());
        assert!(procesar("no es json").is_err());
    }
}
