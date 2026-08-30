up:
	docker compose up --build

down:
	docker compose down

reset:
	docker compose down -v

docs:
	@echo http://localhost:8000/docs
