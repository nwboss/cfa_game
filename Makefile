.PHONY: backend frontend dev

backend:
	./scripts/start_backend.sh

frontend:
	./scripts/start_frontend.sh

dev:
	./scripts/start_all.sh
