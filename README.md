# Voice Pipeline Platform

Production-ready infrastructure for a real-time voice call processing system. Built to handle thousands of concurrent calls with multi-tenant isolation, real-time monitoring, and auto-scaling capabilities.

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌──────────┐
│  Dashboard   │────▶│  Call Processor   │────▶│ PostgreSQL│
│  (React)     │     │  (FastAPI)        │     └──────────┘
└─────────────┘     │                    │     ┌──────────┐
                     │  - Call routing    │────▶│  Redis    │
┌─────────────┐     │  - Multi-tenant    │     └──────────┘
│  Grafana     │────▶│  - WebSocket      │
│              │     │  - Metrics         │
└─────────────┘     └──────────────────┘
       ▲                    │
┌─────────────┐            │
│ Prometheus   │◀───────────┘
│              │         /metrics
└─────────────┘
```

## Tech Stack

| Component | Technology |
|-----------|-----------|
| Backend | Python, FastAPI, SQLAlchemy, asyncio |
| Frontend | React, Recharts, WebSocket |
| Database | PostgreSQL 15, Redis 7 |
| Containers | Docker, Docker Compose |
| Orchestration | Kubernetes (Kustomize) |
| IaC | Terraform (AWS) |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus, Grafana, Alertmanager |

## Quick Start

```bash
git clone <repo-url>
cd voice-pipeline-platform

# Start all services
make up

# Or without make:
docker compose up -d --build
```

Once running:
- **Dashboard**: http://localhost:3000
- **API**: http://localhost:8000/docs
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

## Load Testing

```bash
python3 scripts/load_test.py --duration 60 --max-concurrent 50

# Or with make
make load-test
```

## Project Structure

```
├── services/
│   ├── call-processor/    # FastAPI backend
│   └── dashboard/         # React frontend
├── infra/
│   └── terraform/         # AWS infrastructure (free tier)
├── k8s/
│   ├── base/              # Base Kubernetes manifests
│   └── overlays/          # Environment-specific configs
├── monitoring/
│   ├── prometheus/         # Metrics & alerting rules
│   ├── grafana/           # Dashboards & provisioning
│   └── alertmanager/      # Alert routing
├── scripts/               # Utility scripts
├── .github/workflows/     # CI/CD pipelines
├── docker-compose.yml
└── Makefile
```

## Infrastructure

### Local (Docker Compose)

All services run locally with a single command. Includes full monitoring stack.

### AWS (Terraform)

Free-tier compatible setup: EC2 t2.micro + RDS PostgreSQL. Provisioned with Terraform.

```bash
cd infra/terraform
cp terraform.tfvars.example terraform.tfvars
# Edit with your values
terraform init
terraform plan
terraform apply
```

### Kubernetes

Production-ready manifests with Kustomize overlays for dev and prod.

```bash
# Dev
kubectl apply -k k8s/overlays/dev

# Prod
kubectl apply -k k8s/overlays/prod
```

## Monitoring

- **Prometheus** scrapes metrics from the call processor every 15s
- **Grafana** ships with pre-configured dashboards for call metrics, error rates, and system health
- **Alertmanager** routes alerts based on severity

Key metrics tracked:
- Call volume and throughput
- Active concurrent calls per tenant
- Call duration distribution (p50, p90, p99)
- Error rates and failure reasons

## CI/CD

Two GitHub Actions workflows:
- **CI**: Runs on every push/PR — linting, tests, Docker builds, Terraform validation
- **Deploy**: Manual trigger — builds images, pushes to ECR, deploys to EC2
