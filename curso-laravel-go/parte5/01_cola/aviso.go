package models

import "time"

type Aviso struct {
	ID         int64     `json:"id"`
	ProductoID int64     `json:"producto_id"`
	Mensaje    string    `json:"mensaje"`
	CreatedAt  time.Time `json:"created_at"`
	UpdatedAt  time.Time `json:"updated_at"`
}
