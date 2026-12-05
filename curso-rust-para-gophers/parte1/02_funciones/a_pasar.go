package main

import "fmt"

func contar(v []string) int {
	return len(v)
}

func main() {
	lenguajes := []string{"Go", "Rust", "Zig"}
	fmt.Println("hay", contar(lenguajes))
	fmt.Println("sigo usando:", lenguajes)
}
