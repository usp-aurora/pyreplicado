.PHONY: sync-schema lint format typecheck test test-all install ci

# ── Schema ────────────────────────────────────────────────────────────────────

sync-schema:
	@echo "Regenerating schema from live database..."
	@echo "Tables: $(PYREPLICADO_TABLES)"
	sqlacodegen "$(PYREPLICADO_DATABASE_URL)" \
		--generator declarative \
		--tables "$(PYREPLICADO_TABLES)" \
		--outfile src/pyreplicado/schema/_generated.py
	@echo ""
	@echo "Done. Next steps:"
	@echo "  1. git diff src/pyreplicado/schema/_generated.py"
	@echo "  2. Update schema/__init__.py if tables changed"
	@echo "  3. Update factories/factories.py to match new columns"
	@echo "  4. make ci"

# ── Code quality ──────────────────────────────────────────────────────────────

format:
	ruff format .

lint:
	ruff format --check .
	ruff check .

typecheck:
	mypy src/

# ── Tests ─────────────────────────────────────────────────────────────────────

test:
	pytest -m "not integration"

test-all:
	pytest

# ── Setup ─────────────────────────────────────────────────────────────────────

install:
	pip install -e ".[dev,mssql]"

# ── CI ────────────────────────────────────────────────────────────────────────

ci: lint typecheck test
