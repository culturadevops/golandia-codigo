// banco-seaorm — golandia, «GORM (Go) contra SeaORM (Rust)». El mismo trabajo que go/main.go, fase por fase.
//
//     banco <fase> <dsn>     fases: insertar | lote | por_id | con_posts | actualizar
//
// Imprime una línea «RES {json}» con el tiempo, las operaciones por segundo, la CPU del proceso (getrusage) y su memoria máxima.
use sea_orm::entity::prelude::*;
use sea_orm::sea_query::{Expr, ExprTrait};
use sea_orm::{ConnectOptions, Database, DatabaseConnection, LoaderTrait, QueryOrder, Set};
use std::sync::atomic::{AtomicI64, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Instant;

mod usuario {
    use sea_orm::entity::prelude::*;

    #[derive(Clone, Debug, PartialEq, DeriveEntityModel)]
    #[sea_orm(table_name = "usuarios")]
    pub struct Model {
        #[sea_orm(primary_key)]
        pub id: i64,
        pub nombre: String,
        pub email: String,
        pub edad: i32,
    }

    #[derive(Copy, Clone, Debug, EnumIter, DeriveRelation)]
    pub enum Relation {
        #[sea_orm(has_many = "super::post::Entity")]
        Posts,
    }

    impl Related<super::post::Entity> for Entity {
        fn to() -> RelationDef {
            Relation::Posts.def()
        }
    }

    impl ActiveModelBehavior for ActiveModel {}
}

mod post {
    use sea_orm::entity::prelude::*;

    #[derive(Clone, Debug, PartialEq, DeriveEntityModel)]
    #[sea_orm(table_name = "posts")]
    pub struct Model {
        #[sea_orm(primary_key)]
        pub id: i64,
        pub usuario_id: i64,
        pub titulo: String,
        pub cuerpo: String,
    }

    #[derive(Copy, Clone, Debug, EnumIter, DeriveRelation)]
    pub enum Relation {
        #[sea_orm(belongs_to = "super::usuario::Entity", from = "Column::UsuarioId", to = "super::usuario::Column::Id")]
        Usuario,
    }

    impl Related<super::usuario::Entity> for Entity {
        fn to() -> RelationDef {
            Relation::Usuario.def()
        }
    }

    impl ActiveModelBehavior for ActiveModel {}
}

const N_USUARIOS: i64 = 10000;
const N_POSTS: i64 = 50000;
const N_POR_ID: i64 = 200000;
const N_PAGINAS: i64 = 5000;
const HILOS: usize = 16;

fn cuerpo(j: i64) -> String {
    format!("{:06} ", j).repeat(30)[..200].to_string()
}

// hilos del sistema operativo del proceso al terminar la fase (/proc/self/status)
fn hilos_so() -> String {
    std::fs::read_to_string("/proc/self/status")
        .ok()
        .and_then(|s| s.lines().find(|l| l.starts_with("Threads:")).map(|l| l[8..].trim().to_string()))
        .unwrap_or_else(|| "?".to_string())
}

fn cpu() -> (f64, i64) {
    let mut r: libc::rusage = unsafe { std::mem::zeroed() };
    unsafe { libc::getrusage(libc::RUSAGE_SELF, &mut r) };
    let s = (r.ru_utime.tv_sec + r.ru_stime.tv_sec) as f64 + (r.ru_utime.tv_usec + r.ru_stime.tv_usec) as f64 / 1e6;
    (s, r.ru_maxrss)
}

struct Fallos {
    n: AtomicI64,
    primero: Mutex<Option<String>>,
}

impl Fallos {
    fn ver<T>(&self, r: Result<T, DbErr>) -> Option<T> {
        match r {
            Ok(v) => Some(v),
            Err(e) => {
                self.n.fetch_add(1, Ordering::Relaxed);
                self.primero.lock().unwrap().get_or_insert(e.to_string());
                None
            }
        }
    }
}

#[tokio::main]
async fn main() {
    let args: Vec<String> = std::env::args().collect();
    let (fase, dsn) = (args[1].clone(), args[2].clone());
    let mut opt = ConnectOptions::new(dsn);
    opt.max_connections(HILOS as u32).sqlx_logging(false);
    // Solo para el diagnóstico (diag_ser_orm_red.py). De fábrica, sqlx hace ping a la conexión cada vez que sale del pool.
    let mut nombre = "seaorm";
    if std::env::var("SEAORM_PING").as_deref() == Ok("no") {
        opt.test_before_acquire(false);
        nombre = "seaorm-sin-ping";
    } else if std::env::var("SEAORM_PING").as_deref() == Ok("inactiva") {
        opt.test_before_acquire_if_idle_for(std::time::Duration::from_secs(30));
        nombre = "seaorm-ping-si-inactiva-30s";
    }
    let db: DatabaseConnection = Database::connect(opt).await.expect("conectar");
    let f = Arc::new(Fallos { n: AtomicI64::new(0), primero: Mutex::new(None) });
    let mut comprobacion: i64 = 0;
    let (c0, _) = cpu();
    let t0 = Instant::now();
    let ops: i64;
    match fase.as_str() {
        "insertar" => {
            // uno a uno, una sola conexión a la vez
            for i in 1..=N_USUARIOS {
                let u = usuario::ActiveModel {
                    nombre: Set(format!("usuario {:05}", i)),
                    email: Set(format!("u{:05}@ejemplo.invalid", i)),
                    edad: Set((18 + i % 80) as i32),
                    ..Default::default()
                };
                f.ver(u.insert(&db).await);
            }
            ops = N_USUARIOS;
        }
        "lote" => {
            // 50.000 posts en lotes de 1.000
            let ps: Vec<post::ActiveModel> = (1..=N_POSTS)
                .map(|j| post::ActiveModel {
                    usuario_id: Set(j % N_USUARIOS + 1),
                    titulo: Set(format!("post {:06}", j)),
                    cuerpo: Set(cuerpo(j)),
                    ..Default::default()
                })
                .collect();
            for trozo in ps.chunks(1000) {
                f.ver(post::Entity::insert_many(trozo.to_vec()).exec(&db).await);
            }
            ops = N_POSTS;
        }
        "por_id" | "con_posts" | "actualizar" => {
            // 16 tareas a la vez, cada una toma el siguiente número del contador
            let sig = Arc::new(AtomicI64::new(0));
            let suma = Arc::new(AtomicI64::new(0));
            let total = match fase.as_str() {
                "por_id" => N_POR_ID,
                "con_posts" => N_PAGINAS,
                _ => N_USUARIOS,
            };
            let mut tareas = Vec::new();
            for _ in 0..HILOS {
                let (db, sig, suma, f, fase) = (db.clone(), sig.clone(), suma.clone(), f.clone(), fase.clone());
                tareas.push(tokio::spawn(async move {
                    loop {
                        let k = sig.fetch_add(1, Ordering::Relaxed) + 1;
                        if k > total {
                            return;
                        }
                        match fase.as_str() {
                            "por_id" => {
                                let id = (k * 7919) % N_USUARIOS + 1;
                                if let Some(Some(u)) = f.ver(usuario::Entity::find_by_id(id).one(&db).await) {
                                    suma.fetch_add(u.edad as i64, Ordering::Relaxed);
                                }
                            }
                            "con_posts" => {
                                // como el Preload de GORM: los usuarios, y luego sus posts en una segunda consulta
                                let desde = (k * 37) % (N_USUARIOS - 20) + 1;
                                if let Some(us) = f.ver(
                                    usuario::Entity::find()
                                        .filter(usuario::Column::Id.between(desde, desde + 19))
                                        .order_by_asc(usuario::Column::Id)
                                        .all(&db)
                                        .await,
                                ) {
                                    if let Some(posts) = f.ver(us.load_many(post::Entity, &db).await) {
                                        suma.fetch_add(posts.iter().map(|p| p.len() as i64).sum(), Ordering::Relaxed);
                                    }
                                }
                            }
                            _ => {
                                f.ver(
                                    usuario::Entity::update_many()
                                        .col_expr(usuario::Column::Edad, Expr::col(usuario::Column::Edad).add(1))
                                        .filter(usuario::Column::Id.eq(k))
                                        .exec(&db)
                                        .await,
                                );
                            }
                        }
                    }
                }));
            }
            for t in tareas {
                t.await.unwrap();
            }
            comprobacion = suma.load(Ordering::Relaxed);
            ops = total;
        }
        _ => panic!("fase desconocida"),
    }
    let s = t0.elapsed().as_secs_f64();
    let (c1, rss) = cpu();
    let mut res = serde_json::json!({"fase": fase, "orm": nombre, "s": s, "ops": ops, "ops_s": ops as f64 / s, "cpu_s": c1 - c0,
        "rss_kb": rss, "errores": f.n.load(Ordering::Relaxed), "comprobacion": comprobacion, "hilos_so": hilos_so()});
    if let Some(p) = f.primero.lock().unwrap().clone() {
        res["primer_error"] = serde_json::Value::String(p);
    }
    println!("RES {}", res);
}
