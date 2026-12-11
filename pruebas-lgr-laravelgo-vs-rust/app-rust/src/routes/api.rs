use laravel::prelude::*;

use crate::http::handlers::productos;

pub fn routes(route: &mut Router) {
    route.get("/hola", productos::hola);
    route.get("/productos/{producto}", productos::show);
    route.post("/productos", productos::store);
    route.post("/productos/{producto}/avisar", productos::avisar);

    route.fallback(async || laravel::abort(404));
}
