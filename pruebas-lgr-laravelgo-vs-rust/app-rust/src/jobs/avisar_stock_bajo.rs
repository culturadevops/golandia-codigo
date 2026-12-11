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
