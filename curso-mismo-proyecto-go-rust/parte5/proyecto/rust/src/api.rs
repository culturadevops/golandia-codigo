use crate::{almacen::Enlace, enlace};
use axum::{
    body::Bytes,
    extract::{Path, State},
    http::{header, StatusCode},
    response::{IntoResponse, Response},
    routing::{get, post},
    Router,
};
use redis::{aio::MultiplexedConnection, AsyncCommands};
use serde::{Deserialize, Serialize};
use std::collections::HashMap;
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::Arc;

// Las claves de Redis. Los enlaces, la cola de visitas, el conteo y los trabajos que fallaron.
pub const CLAVE_ENLACES: &str = "corto:enlaces";
pub const CLAVE_COLA: &str = "corto:visitas";
pub const CLAVE_CONTEO: &str = "corto:conteo";
pub const CLAVE_FALLIDAS: &str = "corto:fallidas";

/// Parte 5: el estado son N conexiones multiplexadas a Redis, repartidas por turnos. Con N = 1 (lo de siempre,
/// lo que hace el crate por defecto) es igual que en la parte 3; $CORTO_REDIS_CONEXIONES cambia N.
#[derive(Clone)]
pub struct Estado {
    conexiones: Arc<Vec<MultiplexedConnection>>,
    turno: Arc<AtomicUsize>,
}

impl Estado {
    fn con(&self) -> MultiplexedConnection {
        let i = self.turno.fetch_add(1, Ordering::Relaxed) % self.conexiones.len();
        self.conexiones[i].clone()
    }
}

pub async fn conectar() -> anyhow::Result<MultiplexedConnection> {
    let url = std::env::var("REDIS_URL").unwrap_or_default();
    Ok(redis::Client::open(url)?.get_multiplexed_async_connection().await?)
}

/// Para el worker: el crate redis espera cada respuesta 500 ms como máximo, y un BRPOP de 1 s tarda más.
/// Aquí ese límite sale de $CORTO_REDIS_ESPERA_MS (por defecto, 5000).
pub async fn conectar_worker() -> anyhow::Result<MultiplexedConnection> {
    let url = std::env::var("REDIS_URL").unwrap_or_default();
    let ms = std::env::var("CORTO_REDIS_ESPERA_MS").ok().and_then(|v| v.parse().ok()).unwrap_or(5000);
    let cfg = redis::AsyncConnectionConfig::new().set_response_timeout(Some(std::time::Duration::from_millis(ms)));
    Ok(redis::Client::open(url)?.get_multiplexed_async_connection_with_config(&cfg).await?)
}

pub fn rutas(estado: Estado) -> Router {
    Router::new()
        .route("/salud", get(|| async { "ok\n" }))
        .route("/enlaces", post(crear).get(listar))
        .route("/enlaces/{codigo}", get(ver))
        .route("/{codigo}", get(redirigir))
        .with_state(estado)
}

fn responder<T: Serialize>(estado: StatusCode, v: &T) -> Response {
    let mut json = serde_json::to_string(v).unwrap();
    json.push('\n'); // como el json.Encoder de Go
    (estado, [(header::CONTENT_TYPE, "application/json")], json).into_response()
}

fn fallo(estado: StatusCode, msg: &str) -> Response {
    responder(estado, &serde_json::json!({ "error": msg }))
}

fn fallo_redis(e: redis::RedisError) -> Response {
    fallo(StatusCode::INTERNAL_SERVER_ERROR, &format!("redis: {e}"))
}

#[derive(Deserialize)]
struct Pedido {
    #[serde(default)]
    url: String,
}

/// Visita es un trabajo de la cola: el JSON que deja la API en corto:visitas.
#[derive(Serialize, Deserialize)]
pub struct Visita {
    #[serde(default)]
    pub codigo: String,
}

async fn crear(State(e): State<Estado>, cuerpo: Bytes) -> Response {
    let mut con = e.con();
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
    let nuevo: bool = match con.hset_nx(CLAVE_ENLACES, &c, &p.url).await {
        Ok(n) => n,
        Err(e) => return fallo_redis(e),
    };
    let estado = if nuevo { StatusCode::CREATED } else { StatusCode::OK };
    let mut r = responder(estado, &Enlace { codigo: c.clone(), url: p.url });
    r.headers_mut().insert(header::LOCATION, format!("/{c}").parse().unwrap());
    r
}

async fn listar(State(e): State<Estado>) -> Response {
    let mut con = e.con();
    let todos: HashMap<String, String> = match con.hgetall(CLAVE_ENLACES).await {
        Ok(t) => t,
        Err(e) => return fallo_redis(e),
    };
    let mut lista: Vec<Enlace> = todos.into_iter().map(|(codigo, url)| Enlace { codigo, url }).collect();
    lista.sort_by(|a, b| a.codigo.cmp(&b.codigo));
    responder(StatusCode::OK, &lista)
}

#[derive(Serialize)]
struct ConVisitas {
    codigo: String,
    url: String,
    visitas: i64,
}

/// ver devuelve el enlace con sus visitas, que cuenta el worker.
async fn ver(State(e): State<Estado>, Path(c): Path<String>) -> Response {
    let mut con = e.con();
    let url: Option<String> = match con.hget(CLAVE_ENLACES, &c).await {
        Ok(u) => u,
        Err(e) => return fallo_redis(e),
    };
    let Some(url) = url else {
        return fallo(StatusCode::NOT_FOUND, &format!("no existe el código {c}"));
    };
    let visitas: Option<i64> = match con.hget(CLAVE_CONTEO, &c).await {
        Ok(v) => v,
        Err(e) => return fallo_redis(e),
    };
    responder(StatusCode::OK, &ConVisitas { codigo: c, url, visitas: visitas.unwrap_or(0) })
}

/// redirigir responde ya, y deja la visita en la cola: contarla es trabajo del worker.
async fn redirigir(State(e): State<Estado>, Path(c): Path<String>) -> Response {
    let mut con = e.con();
    let url: Option<String> = match con.hget(CLAVE_ENLACES, &c).await {
        Ok(u) => u,
        Err(e) => return fallo_redis(e),
    };
    let Some(url) = url else {
        return fallo(StatusCode::NOT_FOUND, &format!("no existe el código {c}"));
    };
    let trabajo = serde_json::to_string(&Visita { codigo: c }).unwrap();
    if let Err(e) = con.lpush::<_, _, ()>(CLAVE_COLA, trabajo).await {
        return fallo_redis(e);
    }
    (StatusCode::FOUND, [(header::LOCATION, url)]).into_response()
}

/// Escucha en :puerto hasta recibir SIGTERM o Ctrl+C, y entonces termina las peticiones en curso.
pub async fn servir(puerto: &str) -> anyhow::Result<()> {
    let n: usize = std::env::var("CORTO_REDIS_CONEXIONES").ok().and_then(|v| v.parse().ok()).unwrap_or(1);
    let mut conexiones = Vec::new();
    for _ in 0..n {
        conexiones.push(conectar().await?);
    }
    let estado = Estado { conexiones: Arc::new(conexiones), turno: Arc::new(AtomicUsize::new(0)) };
    let oyente = tokio::net::TcpListener::bind(format!("0.0.0.0:{puerto}")).await?;
    eprintln!("corto: escuchando en :{puerto}");
    axum::serve(oyente, rutas(estado)).with_graceful_shutdown(senal()).await?;
    Ok(())
}

pub async fn senal() {
    let mut term = tokio::signal::unix::signal(tokio::signal::unix::SignalKind::terminate()).unwrap();
    tokio::select! {
        _ = tokio::signal::ctrl_c() => {},
        _ = term.recv() => {},
    }
    eprintln!("corto: apagando");
}
