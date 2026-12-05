use std::rc::Rc;

struct Recurso {
    nombre: &'static str,
}

impl Drop for Recurso {
    fn drop(&mut self) {
        println!("libero {}", self.nombre);
    }
}

// Si de verdad quieres varios dueños, como en Go: Rc cuenta las referencias.
fn main() {
    let a = Rc::new(Recurso { nombre: "compartido" });
    println!("dueños: {}", Rc::strong_count(&a));
    {
        let b = Rc::clone(&a);
        println!("dueños: {} ({} y {})", Rc::strong_count(&a), a.nombre, b.nombre);
    } // b se va: queda un dueño, todavía no se libera
    println!("dueños: {}", Rc::strong_count(&a));
    drop(a); // el último dueño: ahora sí
    println!("fin de main");
}
