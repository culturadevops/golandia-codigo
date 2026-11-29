package models

type Pedido struct {
	ID        int `json:"id"`
	ClienteID int `json:"cliente_id"`
	Total     int `json:"total"`
	Descuento int `json:"descuento"`
}
