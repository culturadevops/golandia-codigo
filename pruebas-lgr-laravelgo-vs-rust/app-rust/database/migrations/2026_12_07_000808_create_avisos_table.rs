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
