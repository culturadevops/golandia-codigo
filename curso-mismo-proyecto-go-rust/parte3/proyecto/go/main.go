// corto: un acortador de enlaces. Parte 3 del curso: la CLI, la API HTTP y el worker.
package main

import (
	"fmt"
	"os"
)

const uso = `uso: corto <comando> [argumentos]

comandos:
  agregar <url>     guarda la URL y escribe su código
  listar            escribe todos los enlaces
  abrir <codigo>    escribe la URL de ese código
  servir            levanta la API HTTP en $CORTO_PUERTO (por defecto, 8080)
  worker            cuenta las visitas que deja la API en la cola de Redis

el archivo es $CORTO_ARCHIVO (por defecto, enlaces.json); la API y el worker usan $REDIS_URL`

func main() {
	if err := correr(os.Args[1:]); err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		os.Exit(1)
	}
}

func correr(args []string) error {
	if len(args) == 0 || args[0] == "-h" || args[0] == "--help" {
		fmt.Println(uso)
		return nil
	}
	if args[0] == "servir" && len(args) == 1 {
		puerto := os.Getenv("CORTO_PUERTO")
		if puerto == "" {
			puerto = "8080"
		}
		return Servir(puerto)
	}
	if args[0] == "worker" && len(args) == 1 {
		return Trabajar()
	}
	archivo := os.Getenv("CORTO_ARCHIVO")
	if archivo == "" {
		archivo = "enlaces.json"
	}
	enlaces, err := Cargar(archivo)
	if err != nil {
		return fmt.Errorf("leyendo %s: %w", archivo, err)
	}
	switch {
	case args[0] == "agregar" && len(args) == 2:
		u := args[1]
		if err := Validar(u); err != nil {
			return err
		}
		c := Codigo(u)
		for _, e := range enlaces {
			if e.Codigo == c {
				fmt.Println(c, "(ya estaba)")
				return nil
			}
		}
		if err := Guardar(archivo, append(enlaces, Enlace{c, u})); err != nil {
			return fmt.Errorf("guardando %s: %w", archivo, err)
		}
		fmt.Println(c)
	case args[0] == "listar" && len(args) == 1:
		for _, e := range enlaces {
			fmt.Println(e.Codigo, e.URL)
		}
	case args[0] == "abrir" && len(args) == 2:
		for _, e := range enlaces {
			if e.Codigo == args[1] {
				fmt.Println(e.URL)
				return nil
			}
		}
		return fmt.Errorf("no existe el código %s", args[1])
	default:
		fmt.Fprintln(os.Stderr, uso)
		os.Exit(2)
	}
	return nil
}
