use crate::{almacen::Enlace, enlace};
use axum::{
    body::Bytes,
    extract::{Path, State},
    http::{header, StatusCode},
    response::{IntoResponse, Response},
    routing::{get, post},
    Router,
};
use serde::Deserialize;
use std::{
    collections::HashMap,
    sync::{Arc, RwLock},
};

/// Los enlaces en memoria. Los datos van DENTRO del candado: sin lock no se llega al mapa.
pub type Estado = Arc<RwLock<HashMap<String, String>>>;

pub fn rutas(estado: Estado) -> Router {
    Router::new()
        .route("/salud", get(|| async { "ok\n" }))
        .route("/enlaces", post(crear).get(listar))
        .route("/enlaces/{codigo}", get(ver))
        .route("/{codigo}", get(redirigir))
        .with_state(estado)
}

fn responder<T: serde::Serialize>(estado: StatusCode, v: &T) -> Response {
    let mut json = serde_json::to_string(v).unwrap();
    json.push('\n'); // como el json.Encoder de Go
    (estado, [(header::CONTENT_TYPE, "application/json")], json).into_response()
}

fn fallo(estado: StatusCode, msg: &str) -> Response {
    responder(estado, &serde_json::json!({ "error": msg }))
}

#[derive(Deserialize)]
struct Pedido {
    #[serde(default)]
    url: String,
}

async fn crear(State(e): State<Estado>, cuerpo: Bytes) -> Response {
    if cuerpo.len() > 4096 {
        return fallo(StatusCode::PAYLOAD_TOO_LARGE, "el cuerpo pasa de 4096 bytes");
    }
    let Ok(p) = serde_json::from_slice::<Pedido>(&cuerpo) else {
        return fallo(StatusCode::BAD_REQUEST, "JSON inválido");
    };
    if let Err(err) = enlace::validar(&p.url) {
        return fallo(StatusCode::UNPROCESSABLE_ENTITY, &err.to_string());
    }
    let c = enlace::codigo(&p.url);
    let existia = e.write().unwrap().insert(c.clone(), p.url.clone()).is_some();
    let estado = if existia { StatusCode::OK } else { StatusCode::CREATED };
    let mut r = responder(estado, &Enlace { codigo: c.clone(), url: p.url });
    r.headers_mut().insert(header::LOCATION, format!("/{c}").parse().unwrap());
    r
}

async fn listar(State(e): State<Estado>) -> Response {
    let mut lista: Vec<Enlace> = e
        .read()
        .unwrap()
        .iter()
        .map(|(c, u)| Enlace { codigo: c.clone(), url: u.clone() })
        .collect();
    lista.sort_by(|a, b| a.codigo.cmp(&b.codigo));
    responder(StatusCode::OK, &lista)
}

async fn ver(State(e): State<Estado>, Path(c): Path<String>) -> Response {
    match e.read().unwrap().get(&c) {
        Some(u) => responder(StatusCode::OK, &Enlace { codigo: c.clone(), url: u.clone() }),
        None => fallo(StatusCode::NOT_FOUND, &format!("no existe el código {c}")),
    }
}

async fn redirigir(State(e): State<Estado>, Path(c): Path<String>) -> Response {
    match e.read().unwrap().get(&c) {
        Some(u) => (StatusCode::FOUND, [(header::LOCATION, u.clone())]).into_response(),
        None => fallo(StatusCode::NOT_FOUND, &format!("no existe el código {c}")),
    }
}

/// Escucha en :puerto hasta recibir SIGTERM o Ctrl+C, y entonces termina las peticiones en curso.
pub async fn servir(puerto: &str) -> anyhow::Result<()> {
    let oyente = tokio::net::TcpListener::bind(format!("0.0.0.0:{puerto}")).await?;
    eprintln!("corto: escuchando en :{puerto}");
    axum::serve(oyente, rutas(Estado::default())).with_graceful_shutdown(senal()).await?;
    Ok(())
}

async fn senal() {
    let mut term = tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate()).unwrap();
    tokio::select! {
        _ = tokio::signal::ctrl_c() => {},
        _ = term.recv() => {},
    }
    eprintln!("corto: apagando");
}

#[cfg(test)]
mod tests {
    use super::*;
    use axum::body::Body;
    use axum::http::Request;
    use http_body_util::BodyExt;
    use tower::ServiceExt; // oneshot: la API se prueba sin abrir un puerto

    #[tokio::test]
    async fn crear_y_redirigir() {
        let app = rutas(Estado::default());
        let pedido = Request::post("/enlaces").body(Body::from(r#"{"url":"https://go.dev"}"#)).unwrap();
        let r = app.clone().oneshot(pedido).await.unwrap();
        assert_eq!(r.status(), StatusCode::CREATED);
        let cuerpo = r.into_body().collect().await.unwrap().to_bytes();
        assert_eq!(cuerpo, "{\"codigo\":\"ZRA12Rz\",\"url\":\"https://go.dev\"}\n");

        let r = app.clone().oneshot(Request::get("/ZRA12Rz").body(Body::empty()).unwrap()).await.unwrap();
        assert_eq!(r.status(), StatusCode::FOUND);
        assert_eq!(r.headers()[header::LOCATION], "https://go.dev");

        let roto = Request::post("/enlaces").body(Body::from(r#"{"url":"#)).unwrap();
        assert_eq!(app.oneshot(roto).await.unwrap().status(), StatusCode::BAD_REQUEST);
    }
}
