package service

import (
	"context"

	"example.com/platform/services/api/internal/repository"
)

func ListOrders(ctx context.Context) ([]repository.Order, error) {
	return repository.FindOrders(ctx)
}
