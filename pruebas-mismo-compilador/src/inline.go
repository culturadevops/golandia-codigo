// inline.go — un programa mínimo para ver qué decide el compilador de Go (go build -gcflags=-m).
package main

func doble(x int) int { return x * 2 }

func main() {
	s := make([]int, 3)
	s[0] = doble(21)
	println(s[0])
}
