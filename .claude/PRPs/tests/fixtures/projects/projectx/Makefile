test:
	pytest services/auth/tests -m "not integration"
	go test ./services/...

lint:
	ruff check .
	golangci-lint run ./...

ci: lint test
