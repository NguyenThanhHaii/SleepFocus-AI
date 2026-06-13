# Deployment Guide

Status: Draft. Complete after backend and frontend are implemented.

## Planned deployment options

1. React frontend on Vercel and FastAPI backend on Render or Hugging Face Spaces.
2. Docker Compose on a VPS with Nginx reverse proxy.

## Local Docker target

```powershell
docker compose -f deployment/docker-compose.yml up --build
```

## Health check

```powershell
curl http://localhost:8000/health
```
