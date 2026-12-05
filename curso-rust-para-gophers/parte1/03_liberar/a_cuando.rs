struct Recurso {
    nombre: &'static str,
}

impl Drop for Recurso {
    fn drop(&mut self) {
        println!("libero {}", self.nombre);
    }
}

fn main() {
    let _a = Recurso { nombre: "a" };
    {
        let _b = Recurso { nombre: "b" };
        println!("fin del bloque interno");
    } // _b sale de su bloque: se libera aquí, siempre
    let c = Recurso { nombre: "c" };
    drop(c); // o antes, si lo pido
    println!("fin de main");
} // _a se libera aquí
