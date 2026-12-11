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
