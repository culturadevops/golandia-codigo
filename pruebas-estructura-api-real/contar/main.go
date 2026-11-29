// contar: cuántos identificadores de primer nivel (tipos, funciones, métodos, variables, constantes y campos)
// son exportados y cuántos no, en los paquetes no-main de un módulo, sin contar los _test.go.
package main

import (
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
	"sort"
	"strings"
)

func main() {
	raiz := os.Args[1]
	por := map[string][2]int{}
	filepath.Walk(raiz, func(p string, info os.FileInfo, err error) error {
		if err != nil || info.IsDir() || !strings.HasSuffix(p, ".go") || strings.HasSuffix(p, "_test.go") {
			return nil
		}
		f, err := parser.ParseFile(token.NewFileSet(), p, nil, 0)
		if err != nil || f.Name.Name == "main" {
			return nil
		}
		dir, _ := filepath.Rel(raiz, filepath.Dir(p))
		c := por[dir]
		cuenta := func(n string) {
			if ast.IsExported(n) {
				c[0]++
			} else {
				c[1]++
			}
		}
		for _, d := range f.Decls {
			switch d := d.(type) {
			case *ast.FuncDecl:
				cuenta(d.Name.Name)
			case *ast.GenDecl:
				for _, s := range d.Specs {
					switch s := s.(type) {
					case *ast.TypeSpec:
						cuenta(s.Name.Name)
						if st, ok := s.Type.(*ast.StructType); ok {
							for _, fl := range st.Fields.List {
								for _, n := range fl.Names {
									cuenta(n.Name)
								}
							}
						}
					case *ast.ValueSpec:
						for _, n := range s.Names {
							cuenta(n.Name)
						}
					}
				}
			}
		}
		por[dir] = c
		return nil
	})
	dirs := []string{}
	for d := range por {
		dirs = append(dirs, d)
	}
	sort.Strings(dirs)
	tot := [2]int{}
	for _, d := range dirs {
		fmt.Printf("%-22s exportados %2d · sin exportar %2d\n", d, por[d][0], por[d][1])
		tot[0] += por[d][0]
		tot[1] += por[d][1]
	}
	fmt.Printf("%-22s exportados %2d · sin exportar %2d\n", "TOTAL", tot[0], tot[1])
}
