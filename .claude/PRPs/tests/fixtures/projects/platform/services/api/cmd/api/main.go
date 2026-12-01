package main

import (
	"log"
	"net/http"

	"example.com/platform/services/api/internal/handler"
)

func main() {
	http.HandleFunc("/orders", handler.Orders)
	log.Fatal(http.ListenAndServe(":8080", nil))
}
