package models

import "time"

type Tarea struct {
	ID        int64     `json:"id"`
	Titulo    string    `json:"titulo"`
	Estado    string    `json:"estado"`
	CreatedAt time.Time `json:"created_at"`
	UpdatedAt time.Time `json:"updated_at"`
}

func (Tarea) TableName() string { return "tareas" }
