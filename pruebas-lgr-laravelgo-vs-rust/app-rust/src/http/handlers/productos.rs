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
