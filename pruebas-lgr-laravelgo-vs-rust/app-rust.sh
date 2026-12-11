#!/bin/bash
# app-rust.sh — golandia 1087. Escribe la app «tienda» encima del esqueleto de `laravel new tienda --rust` (laravel-rust 0.2.0):
# dos migraciones, dos modelos, un trabajo de cola, un handler con 4 acciones y sus rutas. Lo llama crear.sh desde la app.
# La MISMA app que app-go.sh. En Rust no hay make:job ni make:model: esos archivos se escriben a mano.
set -eu
laravel make:migration create_productos_table >/dev/null
laravel make:migration create_avisos_table >/dev/null

cat > "$(ls database/migrations/*_create_productos_table.rs)" <<'EOF'
use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("productos", |table| {
            table.id();
            table.string("nombre");
            table.string("sku").unique();
            table.integer("stock").default(0);
            table.decimal("precio", 10, 2);
            table.timestamps();
        })
        .await
}
EOF
cat > "$(ls database/migrations/*_create_avisos_table.rs)" <<'EOF'
use laravel::db::AnyTransaction;

pub async fn migrate(tx: &mut AnyTransaction<'_>) -> laravel::Result<()> {
    tx.schema()
        .create("avisos", |table| {
            table.id();
            table.foreign_id("producto_id").constrained().cascade_on_delete();
            table.string("mensaje");
            table.timestamps();
        })
        .await
}
EOF

cat > src/models/producto.rs <<'EOF'
use laravel::model::model;
use laravel::numeric::Decimal;
use laravel::time::Timestamp;

#[model]
pub struct Producto {
    pub id: u64,
    pub nombre: String,
    pub sku: String,
    #[default]
    pub stock: i32,
    pub precio: Decimal,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
EOF
cat > src/models/aviso.rs <<'EOF'
use laravel::model::model;
use laravel::time::Timestamp;

#[model]
pub struct Aviso {
    pub id: u64,
    pub producto_id: u64,
    pub mensaje: String,
    pub created_at: Timestamp,
    pub updated_at: Timestamp,
}
EOF
cat > src/models/mod.rs <<'EOF'
mod aviso;
mod producto;
mod user;

pub use aviso::Aviso;
pub use producto::Producto;
pub use user::{User, UserFactory};
EOF

mkdir -p src/jobs
cat > src/jobs/avisar_stock_bajo.rs <<'EOF'
use laravel::model::create;
use laravel::queue::{Queueable, job};

use crate::models::{Aviso, Producto};

#[derive(Queueable)]
pub struct AvisarStockBajo {
    pub producto: Producto,
}

#[job]
impl AvisarStockBajo {
    async fn handle(self) -> laravel::Result<()> {
        let p = self.producto;
        let mensaje = format!("Quedan {} unidades de {}", p.stock, p.sku);
        create!(Aviso { producto_id: p.id, mensaje }).await?;
        Ok(())
    }
}
EOF
cat > src/jobs/mod.rs <<'EOF'
mod avisar_stock_bajo;

pub use avisar_stock_bajo::AvisarStockBajo;
EOF
sed -i 's/^pub mod http;/pub mod http;\npub mod jobs;/' src/lib.rs

cat > src/http/handlers/productos.rs <<'EOF'
use laravel::http::Created;
use laravel::model::create;
use laravel::numeric::Decimal;
use laravel::prelude::*;
use serde_json::{Value, json};

use crate::jobs::AvisarStockBajo;
use crate::models::Producto;

pub async fn hola() -> Json<Value> {
    Json(json!({ "hola": "mundo" }))
}

pub async fn show(producto: Producto) -> Json<Producto> {
    Json(producto)
}

#[laravel::input(fills = Producto)]
#[validate(anyone)]
pub struct NuevoProducto {
    #[validate(required, max_length(100))]
    pub nombre: String,
    #[transform(uppercase)]
    #[validate(required, max_length(20), unique(Producto::sku))]
    pub sku: String,
    #[serde(default)]
    #[validate(min_value(0))]
    pub stock: i32,
    #[validate(required, decimal(2), min_value(0))]
    pub precio: Decimal,
}

pub async fn store(Valid(input): Valid<NuevoProducto>) -> laravel::Result<Created<Producto>> {
    let producto = create!(Producto { ..input }).await?;
    Ok(Created(producto))
}

pub async fn avisar(producto: Producto) -> laravel::Result<Json<Value>> {
    let id = producto.id;
    AvisarStockBajo { producto }.dispatch().await?;
    Ok(Json(json!({ "encolado": true, "producto": id })))
}
EOF
cat > src/http/handlers/mod.rs <<'EOF'
pub mod productos;
pub mod welcome;
EOF

cat > src/routes/api.rs <<'EOF'
use laravel::prelude::*;

use crate::http::handlers::productos;

pub fn routes(route: &mut Router) {
    route.get("/hola", productos::hola);
    route.get("/productos/{producto}", productos::show);
    route.post("/productos", productos::store);
    route.post("/productos/{producto}/avisar", productos::avisar);

    route.fallback(async || laravel::abort(404));
}
EOF
