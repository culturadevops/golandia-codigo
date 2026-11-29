package models

import (
	"github.com/goravel/framework/database/orm"
)

type Producto struct {
	orm.Model
	Nombre string `json:"nombre"`
	Precio int    `json:"precio"`
}
