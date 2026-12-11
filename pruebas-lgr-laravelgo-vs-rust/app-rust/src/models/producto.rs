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
