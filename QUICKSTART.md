# Quick Start Guide

## Local Development (macOS/Linux)

### 1. Clone and Setup

```bash
cd mega-ai-assignment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
make install
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env if needed for local development
```

### 3. Start Services Locally (optional)

If you have PostgreSQL and Redis installed locally:

```bash
# Start PostgreSQL
psql -U postgres -c "CREATE DATABASE orchestration_db OWNER orchestration_user;"

# Start Redis
redis-server
```

### 4. Initialize Database

```bash
make init-db
make seed-db  # Optional: load sample data
```

### 5. Run the API

```bash
make run
```

The API will be available at `http://localhost:8000`

---

## Docker Deployment (Recommended)

### 1. Start Everything

```bash
docker compose up -d
```

### 2. Verify Services

```bash
docker compose ps
```

All services should show "healthy" status.

### 3. Access Services

- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs (Swagger UI)
- **Logs**: http://localhost:8081 (Dozzle)
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### 4. Test the API

This API intentionally exposes exactly five business endpoints, so there is no `/health` endpoint.

macOS/Linux/Git Bash:

```bash
curl -N http://localhost:8000/query/stream \
  -X POST \
  -H "Content-Type: application/json" \
  -d '{"query":"What is artificial intelligence?","context_budget":4096}'
```

PowerShell:

```powershell
$body = @{
  query = "What is artificial intelligence?"
  context_budget = 4096
} | ConvertTo-Json

Invoke-WebRequest `
  -Uri "http://localhost:8000/query/stream" `
  -Method POST `
  -ContentType "application/json" `
  -Body $body `
  -UseBasicParsing
```

### 5. Run Evaluations

```bash
docker compose exec api python run_evaluations.py
```

### 6. View Execution Trace

```bash
# First, get a job_id from a query execution
JOB_ID="your_job_id_here"
curl http://localhost:8000/trace/$JOB_ID | jq .
```

---

## Development Workflow

### Code Organization

```
src/
├── api/              → FastAPI routes and endpoints
├── agents/           → Agent implementations
├── core/             → SharedContext, orchestration
├── db/               → Database models and connections
├── evaluation/       → Evaluation harness
├── tools/            → Tool implementations
├── config.py         → Configuration management
└── logging.py        → Structured logging
```

### Common Tasks

```bash
# Run tests
pytest tests/ -v

# Run specific test
pytest tests/test_core.py::TestSharedContext -v

# Check code quality
make lint

# Format code
make format

# Clean up
make clean
```

---

## Troubleshooting

### Database Connection Error

```
postgresql://orchestration_user:orchestration_pass@postgres:5432/orchestration_db
```

**Solution**: Ensure PostgreSQL service is running:
```bash
docker compose up postgres -d
```

### Port Already in Use

**Error**: `Address already in use: ('0.0.0.0', 8000)`

**Solution**: Change the port in `.env` or docker-compose.yml:
```bash
# In .env
API_PORT=8001
```

### Redis Connection Error

**Solution**: Ensure Redis is running:
```bash
docker compose up redis -d
```

### Out of Memory (Docker)

**Solution**: Increase Docker memory limit:
```bash
# Docker Desktop: Preferences → Resources → Memory
# Or increase in docker-compose.yml:
services:
  api:
    deploy:
      resources:
        limits:
          memory: 2G
```

### Container Won't Start

**Solution**: Check logs:
```bash
docker compose logs -f api
```

---

## Stopping and Cleanup

### Stop Services

```bash
# Keep data
docker compose down

# Remove all data
docker compose down -v
```

### Local Cleanup

```bash
# Deactivate virtual environment
deactivate

# Remove venv
rm -rf venv/

# Clean compiled files
make clean
```

---

## Next Steps

1. **Read the README**: Full architecture and feature overview
2. **Check ARCHITECTURE.md**: Deep dive into design decisions
3. **Run Examples**: `python examples/demo.py`
4. **Explore API**: Visit `http://localhost:8000/docs` for interactive API docs
5. **Review Tests**: `tests/test_core.py` shows usage patterns
6. **Modify Code**: The system is designed to be extended with new agents and tools

---

## Production Deployment

### Using Gunicorn

```bash
pip install gunicorn

gunicorn -w 4 -b 0.0.0.0:8000 wsgi:app
```

### Using Kubernetes

```bash
# Update image reference in deployment
kubectl apply -f k8s/deployment.yaml
```

### Environment Configuration

For production, set these environment variables:

```bash
API_DEBUG=false
LOG_LEVEL=INFO
LOG_FORMAT=json
DATABASE_URL=postgresql://user:pass@prod-db:5432/db
REDIS_URL=redis://prod-redis:6379/0
MAX_CONTEXT_TOKENS=8192
TIMEOUT_SECONDS=30
MAX_RETRIES=3
```

---

## Support

For questions or issues:

1. Check the README for feature overview
2. Review ARCHITECTURE.md for design details
3. Look at test cases in `tests/` for usage examples
4. Check logs: `docker compose logs -f api`
5. Inspect database: `docker compose exec postgres psql -U orchestration_user -d orchestration_db`
