package models

import "time"

type Tarea struct {
	ID        int64     `json:"id"`
	Titulo    string    `json:"titulo"`
	Estado    string    `json:"estado" db:",default"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}
