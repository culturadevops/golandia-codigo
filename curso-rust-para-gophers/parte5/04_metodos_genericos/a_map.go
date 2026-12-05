package main

import (
	"fmt"
	"strings"
)

type Lista[T any] struct{ items []T }

// Go 1.27: un método puede tener sus propios parámetros de tipo (antes, solo las funciones).
func (l Lista[T]) Map[U any](f func(T) U) Lista[U] {
	out := Lista[U]{}
	for _, x := range l.items {
		out.items = append(out.items, f(x))
	}
	return out
}

func main() {
	nombres := Lista[string]{[]string{"go", "rust", "zig"}}
	largos := nombres.Map(func(s string) int { return len(s) })
	mayus := nombres.Map(strings.ToUpper)
	fmt.Println(largos.items, mayus.items)
}
