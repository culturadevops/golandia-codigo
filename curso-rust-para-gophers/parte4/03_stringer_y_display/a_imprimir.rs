use std::fmt;

struct Version {
    mayor: u32,
    menor: u32,
}

impl fmt::Display for Version {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "v{}.{}", self.mayor, self.menor)
    }
}

#[derive(Debug)] // Debug lo escribe el compilador: es el %+v de Go
struct Punto {
    x: i32,
    y: i32,
}

fn main() {
    println!("{}", Version { mayor: 1, menor: 99 }); // {} usa Display
    let p = Punto { x: 3, y: 4 };
    println!("{:?} está a {} del origen", p, p.x.abs() + p.y.abs()); // {:?} usa Debug
}
