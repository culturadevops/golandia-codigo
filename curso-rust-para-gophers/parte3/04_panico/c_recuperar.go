package main

import "fmt"

func seguro(v []int, i int) (n int, err error) {
	defer func() {
		if r := recover(); r != nil {
			err = fmt.Errorf("recuperado: %v", r)
		}
	}()
	return v[i], nil
}

func main() {
	_, err := seguro([]int{1, 2, 3}, 5)
	fmt.Println(err)
	fmt.Println("el programa sigue")
}
