# TELL developer commands. Run `make` (or `make help`) to list them.
# Every target is a thin wrapper: the README of each folder explains the underlying command.

SHELL := /bin/bash
export PATH := $(HOME)/.local/bin:$(PATH)
# Node comes from nvm: load it for npm targets (no-op if node is already on PATH)
NPM := source $(HOME)/.nvm/nvm.sh >/dev/null 2>&1; npm
BACK := cd tell-backend &&
FRONT := cd tell-frontend &&

.DEFAULT_GOAL := help
.PHONY: help install dev back front vllm vllm-install deploy domain firebase prod \
        db-upgrade db-downgrade db-current db-history db-revision translate-starters \
        format lint typecheck test test-back test-front e2e api-test test-ai check

help: ## List the commands
	@grep -hE '^[a-z0-9-]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  \033[36mmake %-14s\033[0m %s\n", $$1, $$2}'

install: ## Install every dependency (uv sync + npm install ×3 + Playwright's Chromium)
	$(BACK) uv sync
	$(FRONT) $(NPM) install && npx playwright install chromium
	cd bruno && $(NPM) install

# ── Run ──────────────────────────────────────────────────────────────
dev: ## Backend + frontend in this terminal, Ctrl+C stops both (in VS Code: Ctrl+Shift+B instead)
	@trap 'kill 0' INT TERM EXIT; \
	(cd tell-backend && uv run tell-backend) & \
	(cd tell-frontend && $(NPM) run dev) & \
	wait

back: ## Backend only, http://localhost:8000 (applies migrations first)
	$(BACK) uv run tell-backend

front: ## Frontend only, http://localhost:5173
	$(FRONT) $(NPM) run dev

# ── Local AI on your GPU (vLLM) ──────────────────────────────────────
# Its own virtualenv (~/vllm-env): vLLM pins its own PyTorch/CUDA, kept apart from the backend's.
# Defaults fit an 8 GB GPU (RTX 4060 Laptop): Qwen3-4B quantized to 4 bits (AWQ, ≈2.7 GB) + room for its cache.
VLLM_ENV   ?= $(HOME)/vllm-env
VLLM_MODEL ?= Qwen/Qwen3-4B-AWQ
VLLM_PORT  ?= 8001
VLLM_ARGS  ?= --max-model-len 8192 --gpu-memory-utilization 0.85 --max-num-seqs 8

vllm-install: ## Install vLLM in ~/vllm-env (once; downloads PyTorch + CUDA, a few GB)
	uv venv $(VLLM_ENV) --python 3.12 --managed-python --allow-existing
	VIRTUAL_ENV=$(VLLM_ENV) uv pip install vllm ziglang
	printf '#!/bin/sh\n# C compiler for Triton (no gcc in WSL without sudo): Zig, from the ziglang package\nexec "$$(dirname "$$0")/python" -m ziglang cc "$$@"\n' > $(VLLM_ENV)/bin/cc
	chmod +x $(VLLM_ENV)/bin/cc

vllm: ## Serve the local model on http://localhost:8001/v1 (first run downloads it). Other: make vllm VLLM_MODEL=…
	CC=$(VLLM_ENV)/bin/cc $(VLLM_ENV)/bin/vllm serve $(VLLM_MODEL) --port $(VLLM_PORT) $(VLLM_ARGS)

# ── Database (uses TELL_DATABASE_URL from tell-backend/.env) ─────────
db-upgrade: ## Apply all migrations
	$(BACK) uv run alembic upgrade head

translate-starters: ## Translate the starters' example sentences ahead (counts first; GO=1 to run; AI=vllm to choose)
	$(BACK) uv run python scripts/translate_starters.py $(if $(GO),--go) $(if $(AI),--ai $(AI))

db-downgrade: ## Undo the last migration
	$(BACK) uv run alembic downgrade -1

db-current: ## Show the migration the database is at
	$(BACK) uv run alembic current

db-history: ## List migrations
	$(BACK) uv run alembic history --verbose

db-revision: ## New migration from model changes: make db-revision m="add word.example"
	@test -n "$(m)" || (echo 'usage: make db-revision m="what changed"'; exit 1)
	$(BACK) uv run alembic revision --autogenerate -m "$(m)"

# ── Quality ─────────────────────────────────────────────────────────
format: ## Auto-format + auto-fix (ruff, prettier, oxlint --fix)
	$(BACK) uv run ruff format src tests && uv run ruff check --fix src tests
	$(FRONT) $(NPM) run format && $(NPM) run lint:fix

lint: ## Linters + format check (ruff, oxlint, prettier)
	$(BACK) uv run ruff check src tests tests_live && uv run ruff format --check src tests tests_live
	$(FRONT) $(NPM) run lint && $(NPM) run format:check

typecheck: ## Type checkers (mypy, tsc)
	$(BACK) uv run mypy
	$(FRONT) $(NPM) run typecheck

test-back: ## Backend unit tests (pytest)
	$(BACK) uv run pytest

test-front: ## Frontend unit tests (Vitest)
	$(FRONT) $(NPM) test

test: test-back test-front ## All unit tests

e2e: ## Browser tests (Playwright, own backend + frontend)
	$(FRONT) $(NPM) run e2e

api-test: ## Every API call with Bruno (own throwaway backend)
	cd bruno && $(NPM) test

test-ai: ## Live AI checks: every AI feature against a real model, looking for bad answers (PROVIDER=claude…)
	$(BACK) TELL_LIVE_PROVIDER=$(or $(PROVIDER),vllm) uv run pytest tests_live -v -rf --tb=line -p no:cacheprovider

check: lint typecheck test api-test e2e ## Everything, as before a commit
	@echo -e "\n\033[32m✔ all checks passed\033[0m"

# ── Deploy (README → Deploying) ──────────────────────────────────────
REGION ?= europe-west1
deploy: ## Secrets → Secret Manager, then build and deploy to Google Cloud Run (README → Deploying)
	$(BACK) uv run python scripts/deploy.py $(REGION)

NVM := source $(HOME)/.nvm/nvm.sh >/dev/null 2>&1;
FIREBASE := npx -y firebase-tools@latest
PROJECT = $$(gcloud config get project 2>/dev/null)
firebase: ## Free address https://tell-language-learner.web.app → the Cloud Run app (once; README → Deploying)
	$(NVM) $(FIREBASE) login
	@# Each step only if not done yet (adding Firebase in the console also creates the site named after the project)
	$(NVM) $(FIREBASE) projects:list | grep -q "$(PROJECT)" || $(FIREBASE) projects:addfirebase $(PROJECT)
	$(NVM) $(FIREBASE) hosting:sites:get tell-language-learner --project $(PROJECT) >/dev/null 2>&1 \
	  || $(FIREBASE) hosting:sites:create tell-language-learner --project $(PROJECT) --non-interactive
	$(NVM) $(FIREBASE) deploy --only hosting --project $(PROJECT) --non-interactive

DOMAIN ?= tell-language-learner.com
domain: ## Put the deployed app at your domain (DOMAIN=…, default tell-language-learner.com) + www, print the DNS records
	gcloud beta run domain-mappings create --service tell --domain $(DOMAIN) --region $(REGION)
	gcloud beta run domain-mappings create --service tell --domain www.$(DOMAIN) --region $(REGION)
	@echo -e "\nAdd these records at your domain registrar:"
	@for d in $(DOMAIN) www.$(DOMAIN); do \
	  gcloud beta run domain-mappings describe --domain $$d --region $(REGION) \
	    --format='yaml(status.resourceRecords)'; \
	done

prod: ## The production setup locally: built app + API on http://localhost:8000 (as in the Docker image)
	$(FRONT) $(NPM) run build
	$(BACK) TELL_STATIC_DIR=../tell-frontend/dist uv run tell-serve
