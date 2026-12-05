use std::fmt;

// Un trait ajeno (Display) en un tipo ajeno (Vec<i32>): la regla del huérfano lo prohíbe.
impl fmt::Display for Vec<i32> {
    fn fmt(&self, f: &mut fmt::Formatter) -> fmt::Result {
        write!(f, "{} números", self.len())
    }
}

fn main() {
    println!("{}", vec![1, 2, 3]);
}
