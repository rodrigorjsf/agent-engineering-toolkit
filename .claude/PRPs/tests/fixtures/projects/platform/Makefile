.PHONY: test-all build-all dev

test-all:
	cd services/api && go test ./...
	cd services/pipeline && uv run pytest
	npm run test --workspace=services/dashboard

build-all:
	cd services/api && go build ./cmd/api
	npm run build --workspaces --if-present

dev:
	docker compose up --build
