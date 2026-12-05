package main

import "fmt"

type Pila[T any] struct {
	items []T
}

func (p *Pila[T]) Push(x T) { p.items = append(p.items, x) }

func (p *Pila[T]) Pop() (T, bool) {
	var cero T
	if len(p.items) == 0 {
		return cero, false // el valor cero de T y un bool
	}
	x := p.items[len(p.items)-1]
	p.items = p.items[:len(p.items)-1]
	return x, true
}

func main() {
	var p Pila[string]
	p.Push("go")
	p.Push("rust")
	for {
		x, ok := p.Pop()
		if !ok {
			break
		}
		fmt.Println("saco", x)
	}
	x, ok := p.Pop()
	fmt.Printf("vacía: %q %v\n", x, ok)
}
