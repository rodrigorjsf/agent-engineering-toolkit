package handler

import (
	"encoding/json"
	"net/http"

	"example.com/platform/services/api/internal/service"
)

func Orders(w http.ResponseWriter, r *http.Request) {
	orders, err := service.ListOrders(r.Context())
	if err != nil {
		http.Error(w, err.Error(), http.StatusInternalServerError)
		return
	}
	_ = json.NewEncoder(w).Encode(orders)
}
