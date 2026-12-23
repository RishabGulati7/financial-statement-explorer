.PHONY: db-up db-down db-shell db-logs db-status db-test db-init

db-up:
	docker compose up -d --wait postgres

db-down:
	docker compose down

db-shell:
	docker compose exec postgres sh -c 'psql -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'

db-logs:
	docker compose logs -f postgres

db-status:
	docker compose ps

db-reset:
	docker compose down -v
	docker compose up -d --wait postgres

db-test:
	python -m pytest tests/test_database_connection.py -v

db-init:
	docker compose exec -T postgres sh -c \
		'psql -v ON_ERROR_STOP=1 -U "$$POSTGRES_USER" -d "$$POSTGRES_DB"'\
		< src/database/scripts/01_create_schema.sql