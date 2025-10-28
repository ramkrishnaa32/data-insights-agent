# Docker Deployment Guide

Complete Docker setup for the Data Insights Agent with FastAPI backend and Streamlit UI.

## 🐳 Services Overview

| Service | Port | Description |
|---------|------|-------------|
| **PostgreSQL** | 5432 | Database server |
| **PgAdmin** | 5050 | Database management UI |
| **FastAPI** | 8000 | Backend API server |
| **Streamlit** | 8501 | Interactive web UI |

## 🚀 Quick Start

### Option 1: Start Everything
```bash
# Start all services
docker compose up --build

# Or run in background
docker compose up -d --build
```

### Option 2: Start Just Streamlit UI
```bash
# This will automatically start dependencies (postgres, api)
./docker-start-streamlit.sh

# Or manually
docker compose up --build streamlit
```

### Option 3: Start Individual Services
```bash
# Just database
docker compose up postgres

# API only (requires database)
docker compose up postgres api

# Everything except Streamlit
docker compose up postgres pgadmin api
```

## 🔧 Environment Configuration

The `.env` file contains all configuration:

```bash
# Database
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres123
POSTGRES_DB=salesdb
POSTGRES_PORT=5432

# Services
API_PORT=8000
STREAMLIT_PORT=8501
PGADMIN_PORT=5050

# PgAdmin
PGADMIN_EMAIL=admin@admin.com
PGADMIN_PASSWORD=admin123
```

## 📱 Access URLs

- **Streamlit UI**: http://localhost:8501
- **FastAPI Docs**: http://localhost:8000/docs
- **FastAPI ReDoc**: http://localhost:8000/redoc
- **PgAdmin**: http://localhost:5050
- **Health Check**: http://localhost:8000/health

## 🛠️ Development Workflow

### Hot Reload Development
```bash
# Start with volume mounts for live editing
docker compose up streamlit

# Edit files in:
# - streamlit/ folder (UI changes)
# - app/ folder (API changes)
# - assistant_tools/ folder (AI changes)

# Changes auto-reload without restart
```

### Building from Scratch
```bash
# Force rebuild all images
docker compose build --no-cache

# Restart with fresh build
docker compose up --build --force-recreate
```

### Viewing Logs
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f streamlit
docker compose logs -f api
docker compose logs -f postgres
```

## 🐛 Troubleshooting

### Common Issues

**Port Already in Use**
```bash
# Check what's using the port
lsof -i :8501  # Streamlit
lsof -i :8000  # API
lsof -i :5432  # PostgreSQL

# Stop conflicting services or change ports in .env
```

**Container Won't Start**
```bash
# Check container status
docker compose ps

# View detailed logs
docker compose logs streamlit

# Restart specific service
docker compose restart streamlit
```

**Import Errors in Streamlit**
```bash
# Check Python path setup
docker compose exec streamlit python -c "import sys; print(sys.path)"

# Verify assistant_tools is accessible
docker compose exec streamlit python -c "from assistant_tools.api_client import APIClient; print('OK')"
```

**Database Connection Issues**
```bash
# Check if database is ready
docker compose exec postgres pg_isready -U postgres -d salesdb

# Test API database connection
curl http://localhost:8000/health
```

### Clean Reset
```bash
# Stop all services
docker compose down

# Remove volumes (clears database data)
docker compose down -v

# Remove images
docker compose down --rmi all

# Complete fresh start
docker compose up --build
```

## 📊 Service Dependencies

```
┌─────────────┐
│ Streamlit   │ :8501
│     ↓       │
│   FastAPI   │ :8000
│     ↓       │
│ PostgreSQL  │ :5432
└─────────────┘

PgAdmin :5050 → PostgreSQL :5432
```

**Startup Order:**
1. PostgreSQL starts first
2. FastAPI waits for PostgreSQL health check
3. Streamlit waits for FastAPI health check
4. PgAdmin connects to PostgreSQL

## 🔒 Security Notes

- **Non-root user**: All containers run as non-root user `apiuser` (UID 1000)
- **Read-only volumes**: Application code mounted read-only
- **Network isolation**: Services communicate on isolated `sales_network`
- **Health checks**: All services have health check endpoints

## 🚀 Production Deployment

### Docker Compose Production
```bash
# Use production compose file (if created)
docker compose -f docker-compose.prod.yml up -d

# Or with environment override
POSTGRES_PASSWORD=secure_password docker compose up -d
```

### Environment Variables for Production
```bash
# Override in production .env
POSTGRES_PASSWORD=secure_random_password
PGADMIN_PASSWORD=secure_admin_password
API_PORT=8000
STREAMLIT_PORT=8501
```

### Scaling Services
```bash
# Scale Streamlit for load balancing
docker compose up --scale streamlit=3

# Note: You'll need a load balancer for multiple Streamlit instances
```

## 📈 Monitoring

### Container Stats
```bash
# Resource usage
docker stats

# Service health
docker compose ps
```

### Application Health
```bash
# API health
curl http://localhost:8000/health

# Database health
docker compose exec postgres pg_isready -U postgres
```

## 🔄 Updates

### Update Application Code
```bash
# Pull latest changes
git pull

# Rebuild and restart
docker compose up --build
```

### Update Dependencies
```bash
# Edit requirements.txt
# Rebuild with no cache
docker compose build --no-cache
docker compose up
```

This Docker setup provides a complete, production-ready deployment for the Data Insights Agent!