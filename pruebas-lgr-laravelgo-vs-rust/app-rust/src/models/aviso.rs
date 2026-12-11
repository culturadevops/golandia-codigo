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
