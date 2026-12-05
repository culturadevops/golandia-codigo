package main

import "fmt"

func Max[T any](a, b T) T { // any: cualquier tipo, pero entonces no sé compararlos
	if a > b {
		return a
	}
	return b
}

func main() {
	fmt.Println(Max(3, 7))
}
