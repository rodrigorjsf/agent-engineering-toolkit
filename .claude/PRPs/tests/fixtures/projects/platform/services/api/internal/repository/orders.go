package repository

import "context"

type Order struct {
	ID    string `json:"id"`
	Total int    `json:"total"`
}

func FindOrders(_ context.Context) ([]Order, error) {
	return []Order{{ID: "o-1", Total: 1200}}, nil
}
