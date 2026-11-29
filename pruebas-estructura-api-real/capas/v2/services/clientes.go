package services

import (
	"errors"

	"tienda/models"
	"tienda/repositories"
)

var ErrNombreVacio = errors.New("el nombre no puede estar vacío")

type ClientesService struct {
	Repo *repositories.ClientesRepo
}

func (s *ClientesService) Crear(nombre string) (models.Cliente, error) {
	if nombre == "" {
		return models.Cliente{}, ErrNombreVacio
	}
	return s.Repo.Guardar(models.Cliente{Nombre: nombre}), nil
}
