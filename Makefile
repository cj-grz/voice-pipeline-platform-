.PHONY: help up down logs ps restart clean test load-test seed tf-init tf-plan tf-apply

help: ## Show available commands
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

up: ## Start all services
	docker compose up -d --build

down: ## Stop all services
	docker compose down

logs: ## Tail service logs
	docker compose logs -f

ps: ## Show running services
	docker compose ps

restart: ## Restart all services
	docker compose down && docker compose up -d --build

clean: ## Stop services and remove volumes
	docker compose down -v

test: ## Run backend tests
	docker compose exec call-processor pytest -v

load-test: ## Run load test against the API
	python3 scripts/load_test.py

seed: ## Seed sample data
	python3 scripts/seed.py

tf-init: ## Initialize Terraform
	terraform -chdir=infra/terraform init

tf-plan: ## Plan Terraform changes
	terraform -chdir=infra/terraform plan

tf-apply: ## Apply Terraform changes
	terraform -chdir=infra/terraform apply
