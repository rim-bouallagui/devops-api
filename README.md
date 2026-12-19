# Task API - Projet DevOps

![CI](https://github.com/rim-bouallagui/devops-api/actions/workflows/ci.yml/badge.svg)

API REST de gestion de tâches (FastAPI) déployée avec un pipeline DevOps complet : CI/CD, observabilité, sécurité (SAST/DAST), Docker et Kubernetes.

- Image Docker : https://hub.docker.com/r/bouallegui/task-api
- Dépôt : https://github.com/rim-bouallagui/devops-api

## Architecture

```
Développeur -> GitHub (issues, PR, review) -> GitHub Actions
                                              |- build + tests (pytest)
                                              |- SAST (Bandit)
                                              |- DAST (OWASP ZAP)
                                              '- build + push Docker Hub + scan Trivy
Docker Hub -> Kubernetes (kind) : Deployment x2 + Service
API (/metrics) <- Prometheus <- Grafana (dashboard)
```

## Stack

| Domaine | Outil |
|---|---|
| Backend | Python 3.12, FastAPI |
| Tests | pytest |
| CI/CD | GitHub Actions |
| Conteneurs | Docker, Docker Compose, Docker Hub |
| Métriques | prometheus-fastapi-instrumentator, Prometheus, Grafana |
| Logs | Logs JSON structurés |
| Tracing | OpenTelemetry |
| SAST | Bandit, Trivy (image) |
| DAST | OWASP ZAP baseline |
| Orchestration | Kubernetes (kind) |

## Lancer en local

```bash
python -m venv venv
source venv/Scripts/activate    # Linux/Mac : source venv/bin/activate
pip install -r requirements.txt
pytest
uvicorn app.main:app --reload
```
API : http://localhost:8000/docs

## Docker

```bash
# Image publiée
docker run -p 8000:8000 bouallegui/task-api:latest

# Stack complète (API + Prometheus + Grafana)
docker compose up --build
```

| Service | URL |
|---|---|
| API (Swagger) | http://localhost:8000/docs |
| Métriques | http://localhost:8080/metrics |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 (admin / admin) |

Grafana : ajouter la source de données Prometheus (`http://prometheus:9090`), puis les requêtes :
- `sum by (handler) (rate(http_requests_total[1m]))`
- `histogram_quantile(0.95, sum(rate(http_request_duration_seconds_bucket[1m])) by (le))`

## Kubernetes (kind)

```bash
kind create cluster --name devops
kubectl apply -f k8s/
kubectl get pods,svc,deployments
kubectl port-forward service/task-api 8080:8000
```
API : http://localhost:8080/docs

## Exemples d'API

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/tasks -H "Content-Type: application/json" -d '{"title": "demo", "done": false}'
curl http://localhost:8000/tasks
curl http://localhost:8000/tasks/1
curl -X DELETE http://localhost:8000/tasks/1
```

| Méthode | Route | Description |
|---|---|---|
| GET | /health | État du service |
| GET | /metrics | Métriques Prometheus |
| GET | /tasks | Liste des tâches |
| POST | /tasks | Crée une tâche |
| GET | /tasks/{id} | Lit une tâche (404 si absente) |
| DELETE | /tasks/{id} | Supprime une tâche (404 si absente) |

## Pipeline CI/CD

Jobs de `.github/workflows/ci.yml` :
1. `build-test` : installation et tests pytest.
2. `sast` : analyse Bandit (rapport en artefact).
3. `dast` : lancement de l'API puis scan OWASP ZAP (rapport en artefact).
4. `docker` (sur `main` uniquement) : build, push sur Docker Hub, scan Trivy.

## Observabilité

- **Métriques** : `/metrics` (requêtes, durées), dashboard Grafana.
- **Logs** : JSON structuré pour chaque requête (méthode, chemin, statut, durée).
- **Tracing** : spans OpenTelemetry (service `task-api`).

## Sécurité

- SAST Bandit : aucune faille sur le code (`docs/security/bandit-report.txt`).
- DAST ZAP : 0 alerte High/Medium/Low, 5 alertes informatives (`docs/security/zap-report.html`).
- Trivy : 0 vulnérabilité dans les dépendances Python, failles du système de base Debian sans correctif disponible.
- Conteneur exécuté en utilisateur non-root.

## Captures

| | |
|---|---|
| ![Swagger](docs/screenshots/swagger.png) | ![Métriques](docs/screenshots/metrics.png) |
| ![Logs JSON](docs/screenshots/logs-json.png) | ![Tracing](docs/screenshots/tracing.png) |
| ![Prometheus](docs/screenshots/prometheus-targets.png) | ![Grafana](docs/screenshots/grafana-dashboard.png) |
| ![CI](docs/screenshots/ci-run.png) | ![Docker Hub](docs/screenshots/dockerhub.png) |
| ![Kubernetes](docs/screenshots/k8s-pods.png) |

## Auteur

Rim Bouallagui