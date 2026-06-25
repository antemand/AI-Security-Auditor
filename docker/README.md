# AI Security Auditor - Docker Deployment

This directory contains Docker configuration for deploying the AI Security Auditor application.

## Services

The application consists of the following services:

1. **Backend**: Python FastAPI service for security analysis
2. **Frontend**: React.js web interface
3. **Database**: PostgreSQL for data storage
4. **Redis**: Caching layer

## Quick Start

### Prerequisites

- Docker Engine (v20.10+)
- Docker Compose (v2.0+)
- At least 4GB RAM and 2 CPU cores

### Building and Running

```bash
# Build and start all services
docker-compose up --build

# Start services in detached mode
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f

# Rebuild specific service
docker-compose build backend
```

### Configuration

Environment variables can be configured in the `docker-compose.yml` file or by creating a `.env` file.

### Ports

- Backend API: `http://localhost:8000`
- Frontend: `http://localhost:3000`
- Database: `localhost:5432`
- Redis: `localhost:6379`

### Health Checks

All services include health checks:

- Backend: `/health` endpoint
- Frontend: HTTP status check
- Database: `pg_isready` check
- Redis: `PING` command

### Volumes

Persistent data is stored in Docker volumes:

- `postgres_data`: PostgreSQL database files
- `redis_data`: Redis persistent storage

### Development Workflow

For development, you can use the following approach:

```bash
# Start only backend services
docker-compose up backend database redis

# Run frontend locally
cd frontend
npm install
npm run dev

# Access backend API at http://localhost:8000
# Access frontend at http://localhost:3000 (local dev server)
```

### Production Deployment

For production deployment:

1. Set `ENVIRONMENT=production` in backend service
2. Configure proper secrets and API keys
3. Set up reverse proxy (Nginx, Traefik)
4. Configure HTTPS with Let's Encrypt
5. Set up monitoring and logging

### Troubleshooting

**Common Issues:**

1. **Port conflicts**: Ensure ports 8000, 3000, 5432, 6379 are available
2. **Permission issues**: Use `docker-compose down -v` to clean up volumes if needed
3. **Memory limits**: Increase Docker resource limits if services crash
4. **Network issues**: Check Docker network with `docker network inspect`

**Debugging:**

```bash
# Access backend container
docker-compose exec backend sh

# Access database
docker-compose exec database psql -U security_auditor -d security_auditor

# Access Redis
docker-compose exec redis redis-cli
```

### Scaling

For production scaling:

```yaml
# Example scaled configuration
services:
  backend:
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '1.0'
          memory: '1G'

  frontend:
    deploy:
      replicas: 2
      resources:
        limits:
          cpus: '0.5'
          memory: '512M'
```

## Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Frontend  │───▶│   Backend   │───▶│   Database   │
└─────────────┘    └─────────────┘    └─────────────┘
       ▲                  ▲  ▲                  ▲
       │                  │  │                  │
┌──────┴───────┐    ┌─────┴──┴─────┐    ┌──────┴───────┐
│    User      │    │    Redis     │    │   Reports     │
└──────────────┘    └──────────────┘    └──────────────┘
```

## Security Considerations

1. **Secrets Management**: Use Docker secrets or vault for sensitive data
2. **Network Isolation**: Configure Docker networks appropriately
3. **Resource Limits**: Set CPU and memory limits
4. **Regular Updates**: Keep base images updated
5. **Monitoring**: Set up logging and monitoring

## Maintenance

```bash
# Update dependencies
docker-compose pull

# Clean up unused resources
docker system prune -f

# Backup database
docker-compose exec database pg_dump -U security_auditor security_auditor > backup.sql
```

## Support

For issues with Docker deployment:

1. Check service logs: `docker-compose logs <service>`
2. Verify container status: `docker-compose ps`
3. Inspect container resources: `docker stats`
4. Review Docker documentation for specific errors