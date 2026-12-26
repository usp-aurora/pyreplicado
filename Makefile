-include .env

TABLES := $(shell uv run python -c \
	"ts=[l.strip()[2:] for l in open('src/pyreplicado/tables.yaml') if l.strip().startswith('- ')]; print(','.join(ts))")

.PHONY: sync-schema check-connection lint format typecheck test test-all install ci

# ── Connection ────────────────────────────────────────────────────────────────

check-connection:
	uv run python scripts/check_connection.py

# ── Schema ────────────────────────────────────────────────────────────────────

sync-schema:
	@echo "Regenerating schema from live database..."
	@echo "Tables: $(TABLES)"
	uv run sqlacodegen "$(PYREPLICADO_DATABASE_URL)" \
		--generator declarative \
		--tables "$(TABLES)" \
		--outfile src/pyreplicado/schema/_generated.py
	uv run ruff format src/pyreplicado/schema/_generated.py
	@echo ""
	@echo "Done. Next steps:"
	@echo "  1. git diff src/pyreplicado/schema/_generated.py"
	@echo "  2. Update schema/__init__.py if tables changed"
	@echo "  3. Update factories/factories.py to match new columns"
	@echo "  4. make ci"

# ── Code quality ──────────────────────────────────────────────────────────────

format:
	uv run ruff format .
	uv run ruff check --fix .

lint:
	uv run ruff format --check .
	uv run ruff check .

typecheck:
	uv run mypy src/

# ── Tests ─────────────────────────────────────────────────────────────────────

test:
	uv run pytest -m "not integration"

test-all:
	uv run pytest

# ── Setup ─────────────────────────────────────────────────────────────────────

install:
	uv sync --extra dev

# ── CI ────────────────────────────────────────────────────────────────────────

ci: lint typecheck test
