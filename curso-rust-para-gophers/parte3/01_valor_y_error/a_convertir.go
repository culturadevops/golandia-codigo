package main

import (
	"fmt"
	"strconv"
)

func main() {
	for _, texto := range []string{"42", "cuarenta"} {
		n, err := strconv.Atoi(texto)
		if err != nil {
			fmt.Println("error:", err)
			continue
		}
		fmt.Println("número:", n)
	}
}
