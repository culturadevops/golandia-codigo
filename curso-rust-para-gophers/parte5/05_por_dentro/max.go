package main

import (
	"cmp"
	"fmt"
)

//go:noinline
func Max[T cmp.Ordered](a, b T) T {
	if a > b {
		return a
	}
	return b
}

type Id int

func main() {
	fmt.Println(Max(3, 7), Max(Id(1), Id(2)), Max(int64(4), int64(5)))
	fmt.Println(Max(2.5, 1.5), Max("go", "rust"))
}
