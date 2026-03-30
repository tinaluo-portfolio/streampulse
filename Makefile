.PHONY: help setup install local-run test lint format typecheck dbt-run dbt-test deploy destroy clean

help:
	@echo "StreamPulse — Available Commands"
	@echo ""
	@echo "  Setup"
	@echo "    make setup        Install all dependencies + pre-commit hooks"
	@echo "    make install      Install Python package in editable mode"
	@echo ""
	@echo "  Local Development"
	@echo "    make local-run    Start full local stack (Dagster + API + Dashboard)"
	@echo "    make dagster      Start Dagster UI only"
	@echo "    make api          Start FastAPI server only"
	@echo "    make dashboard    Start Streamlit dashboard only"
	@echo ""
	@echo "  Data Pipeline"
	@echo "    make ingest       Run all ingestion assets"
	@echo "    make enrich       Run AI enrichment"
	@echo "    make dbt-run      Run all dbt models"
	@echo "    make dbt-test     Run dbt tests"
	@echo ""
	@echo "  Quality"
	@echo "    make test         Run pytest suite"
	@echo "    make lint         Run ruff linter"
	@echo "    make format       Run ruff formatter"
	@echo "    make typecheck    Run mypy type checker"
	@echo "    make check        Run lint + typecheck + test"
	@echo ""
	@echo "  AWS"
	@echo "    make deploy       Deploy infrastructure + code to AWS"
	@echo "    make tf-plan      Preview Terraform changes"
	@echo "    make tf-apply     Apply Terraform changes"
	@echo "    make destroy      Tear down all AWS resources"

# ── Setup ─────────────────────────────────────────────────────────────────────

setup: install
	pre-commit install
	@echo "Setup complete. Copy .env.example to .env and fill in your API keys."
	cp -n .env.example .env || true

install:
	pip install -e ".[dev]"

# ── Local Development ──────────────────────────────────────────────────────────

local-run:
	docker compose up

dagster:
	DAGSTER_HOME=$(PWD)/.dagster dagster dev -m streampulse

api:
	uvicorn streampulse.api.main:app --reload --host 0.0.0.0 --port 8000

dashboard:
	streamlit run dashboard/app.py

# ── Data Pipeline ──────────────────────────────────────────────────────────────

ingest:
	DAGSTER_HOME=$(PWD)/.dagster dagster asset materialize \
		--select "raw_twitch_streams,raw_youtube_streams,raw_reddit_posts"

enrich:
	DAGSTER_HOME=$(PWD)/.dagster dagster asset materialize --select "enriched_posts"

dbt-run:
	cd transform && dbt run --profiles-dir .

dbt-test:
	cd transform && dbt test --profiles-dir .

dbt-docs:
	cd transform && dbt docs generate --profiles-dir . && dbt docs serve --profiles-dir .

# ── Quality ───────────────────────────────────────────────────────────────────

test:
	pytest tests/ -v --cov=src/streampulse --cov-report=term-missing

lint:
	ruff check src/ tests/ lambdas/

format:
	ruff format src/ tests/ lambdas/

typecheck:
	mypy src/streampulse

check: lint typecheck test

# ── AWS Deployment ─────────────────────────────────────────────────────────────

tf-plan:
	cd terraform && terraform plan -var-file=terraform.tfvars

tf-apply:
	cd terraform && terraform apply -var-file=terraform.tfvars

deploy: tf-apply
	@echo "Packaging and deploying Lambda functions..."
	./scripts/deploy_lambdas.sh

destroy:
	@echo "WARNING: This will delete all AWS resources."
	@read -p "Type 'yes' to confirm: " confirm && [ "$$confirm" = "yes" ] \
		&& cd terraform && terraform destroy -var-file=terraform.tfvars \
		|| echo "Aborted."

# ── Cleanup ───────────────────────────────────────────────────────────────────

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage
	rm -rf transform/target transform/dbt_packages
	@echo "Cleaned."
