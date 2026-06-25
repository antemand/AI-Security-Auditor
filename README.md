# AI Security Auditor

**Advanced Security Analysis Platform for Source Code Repositories**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org)
[![React](https://img.shields.io/badge/react-18.2%2B-blue)](https://reactjs.org)
[![Docker](https://img.shields.io/badge/docker-20.10%2B-blue)](https://www.docker.com)

## Overview

AI Security Auditor is a comprehensive security analysis platform that performs static code analysis to detect vulnerabilities, security issues, and code quality problems in source code repositories. The platform combines advanced AST-based analysis with a modern web interface to provide developers and security teams with powerful insights into their codebase security posture.

## Features

### Core Security Analysis

- **Repository Scanning**: Comprehensive file inventory and structural analysis
- **Language Detection**: Automatic identification of programming languages
- **AST-Based Analysis**: Deep code parsing for accurate vulnerability detection
- **Pattern Matching**: Rule-based detection of common security issues

### Vulnerability Detection

- **SQL Injection**: Detection of unsafe SQL query construction
- **Command Injection**: Identification of dangerous shell command usage
- **Hardcoded Secrets**: Discovery of credentials and API keys in source code
- **Unsafe Deserialization**: Detection of dangerous serialization practices
- **Weak Cryptography**: Identification of deprecated cryptographic algorithms
- **Code Injection**: Detection of dangerous `eval()` and `exec()` usage
- **XSS Vulnerabilities**: Cross-site scripting vulnerability detection
- **Path Traversal**: Identification of unsafe file path handling
- **Input Validation**: Detection of missing input sanitization

### Web Interface

- **Interactive Dashboard**: Real-time security metrics and visualizations
- **Findings Management**: Categorized vulnerability tracking
- **Repository Management**: Scan history and comparison
- **Report Generation**: Comprehensive security reports
- **Dark/Light Mode**: Customizable user interface

### Deployment & Integration

- **Docker Containerization**: Complete environment with all dependencies
- **Microservices Architecture**: Scalable service-based design
- **REST API**: FastAPI backend with comprehensive endpoints
- **Database Integration**: PostgreSQL for persistent storage
- **Caching Layer**: Redis for performance optimization

## Tech Stack

### Backend

- **Framework**: FastAPI 0.110.0
- **Language**: Python 3.10+
- **AST Parsing**: Python `ast` module
- **Data Analysis**: NetworkX 3.6.1, ReportLab 5.0.0
- **Testing**: Pytest 8.1.1, Black 24.3.0, Flake8 7.0.0, Mypy 1.9.0

### Frontend

- **Framework**: React 18.2.0
- **Build Tool**: Vite 5.2.0
- **Routing**: React Router 6.22.3
- **Styling**: Tailwind CSS 3.4.3
- **Linting**: ESLint 8.57.0, Prettier 3.2.5

### Infrastructure

- **Containerization**: Docker 20.10+, Docker Compose 2.0+
- **Database**: PostgreSQL 16
- **Caching**: Redis 7
- **Reverse Proxy**: Nginx/Traefik (production)

## Architecture

```mermaid
graph TD
    A[User] --> B[Frontend: React]
    B --> C[Backend: FastAPI]
    C --> D[Database: PostgreSQL]
    C --> E[Cache: Redis]
    C --> F[Reports]
    G[Repository] --> C
    H[Security Rules] --> C

    style A fill:#4CAF50,stroke:#388E3C
    style B fill:#2196F3,stroke:#1976D2
    style C fill:#FF9800,stroke:#F57C00
    style D fill:#9C27B0,stroke:#7B1FA2
    style E fill:#F44336,stroke:#D32F2F
    style F fill:#607D8B,stroke:#455A64
    style G fill:#795548,stroke:#5D4037
    style H fill:#009688,stroke:#00796B
```

## Project Structure

```
ai-security-auditor/
├── backend/                  # Python backend
│   ├── app/                   # Main application
│   │   ├── analyzers/         # Security analyzers
│   │   ├── scanner/           # Repository scanning
│   │   ├── core/              # Core functionality
│   │   ├── database/          # Database models
│   │   ├── graph/             # Graph analysis
│   │   ├── llm/               # AI/ML components
│   │   ├── reports/           # Report generation
│   │   └── utils/             # Utilities
│   └── requirements.txt       # Python dependencies
├── frontend/                  # React frontend
│   ├── src/                   # Source code
│   │   ├── components/        # UI components
│   │   ├── pages/             # Application pages
│   │   ├── services/          # API services
│   │   ├── types/             # TypeScript types
│   │   ├── App.jsx            # Main application
│   │   └── main.jsx           # Entry point
│   └── package.json           # JavaScript dependencies
├── docker/                    # Docker configuration
│   ├── docker-compose.yml     # Service orchestration
│   ├── Dockerfile             # Backend container
│   └── README.md              # Docker documentation
├── tests/                     # Test suite
│   └── test_scanner.py        # Scanner tests
├── docs/                      # Documentation
└── .gitignore                 # Git ignore rules
```

## Prerequisites

### System Requirements

- **Operating System**: Linux, macOS, or Windows (WSL2 recommended)
- **CPU**: 2+ cores
- **RAM**: 4GB+ (8GB recommended for large repositories)
- **Disk Space**: 2GB+ free space

### Software Requirements

- **Docker**: Version 20.10+
- **Docker Compose**: Version 2.0+
- **Python**: Version 3.10+ (for local development)
- **Node.js**: Version 18+ (for frontend development)
- **Git**: Version 2.0+

## Installation

### Quick Start with Docker

```bash
# Clone the repository
git clone https://github.com/antemand/AI-Security-Auditor.git
cd AI-Security-Auditor

# Start all services
docker-compose up --build

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# Database: localhost:5432
# Redis: localhost:6379
```

### Local Development Setup

#### Backend Setup

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Start development server
uvicorn app.main:app --reload --port 8000
```

#### Frontend Setup

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build
```

## Configuration

### Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Backend Configuration
ENVIRONMENT=development
PYTHONPATH=/app
API_PORT=8000

# Database Configuration
DB_HOST=localhost
DB_PORT=5432
DB_NAME=security_auditor
DB_USER=security_auditor
DB_PASSWORD=secure_password

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0

# Security Settings
JWT_SECRET=your_secure_jwt_secret
JWT_ALGORITHM=HS256
JWT_EXPIRE_MINUTES=30

# API Rate Limiting
RATE_LIMIT=100
RATE_LIMIT_MINUTES=1
```

### Docker Configuration

Edit `docker/docker-compose.yml` to customize:

- Service ports
- Resource limits
- Volume mappings
- Environment variables
- Network settings

## Running Locally

### Start All Services

```bash
# In project root
docker-compose up -d

# Verify services are running
docker-compose ps

# View logs
docker-compose logs -f
```

### Access the Application

- **Frontend**: [http://localhost:3000](http://localhost:3000)
- **Backend API**: [http://localhost:8000](http://localhost:8000)
- **API Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs) (Swagger UI)
- **Health Check**: [http://localhost:8000/health](http://localhost:8000/health)

### Common Commands

```bash
# Stop all services
docker-compose down

# Rebuild specific service
docker-compose build backend

# Access backend container
docker-compose exec backend sh

# Access database
docker-compose exec database psql -U security_auditor -d security_auditor

# Access Redis
docker-compose exec redis redis-cli
```

## Development

### Development Workflow

```bash
# Start backend services only
docker-compose up backend database redis

# Run frontend locally
cd frontend
npm run dev

# Run backend tests
cd backend
pytest tests/ -v

# Run frontend linting
cd frontend
npm run lint

# Format code
cd backend
black .
flake8 .

cd frontend
npm run format
```

### Debugging

```bash
# Python debugging
python -m pdb app/main.py

# Frontend debugging
# Use browser developer tools (F12)
# Vite provides source maps for debugging

# API testing
curl -X POST http://localhost:8000/api/scan \
  -H "Content-Type: application/json" \
  -d '{"repository_path": "/path/to/repo"}'
```

## Build

### Production Build

```bash
# Build frontend
cd frontend
npm run build

# Build Docker images
docker-compose build --no-cache

# Tag and push images (example)
docker tag ai-security-auditor-backend yourregistry/ai-security-auditor-backend:latest
docker push yourregistry/ai-security-auditor-backend:latest
```

### Build Configuration

- **Frontend**: Vite production build with optimizations
- **Backend**: Python wheel build with dependencies
- **Docker**: Multi-stage builds for optimized images

## Deployment

### Production Deployment

```bash
# Set production environment
export ENVIRONMENT=production

# Start services in production mode
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Configure reverse proxy (Nginx example)
# See docs/nginx-config.example for configuration
```

### Scaling Configuration

```yaml
# Example docker-compose.override.yml for scaling
version: '3.8'

services:
  backend:
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '1.0'
          memory: '1G'
    environment:
      - ENVIRONMENT=production

  frontend:
    deploy:
      replicas: 2
      resources:
        limits:
          cpus: '0.5'
          memory: '512M'
```

### Monitoring Setup

```bash
# Add monitoring services to docker-compose.yml
services:
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml

  grafana:
    image: grafana/grafana
    ports:
      - "3001:3000"
    volumes:
      - grafana_data:/var/lib/grafana
```

## API Documentation

### Base URL

```
http://localhost:8000/api/v1
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/scan` | Scan a repository for vulnerabilities |
| GET | `/scan/{scan_id}` | Get scan results |
| GET | `/findings` | List all findings |
| GET | `/findings/{finding_id}` | Get specific finding details |
| POST | `/repositories` | Add repository to monitor |
| GET | `/repositories` | List monitored repositories |
| GET | `/stats` | Get security statistics |
| GET | `/health` | Health check endpoint |

### Request Examples

**Scan Repository**
```bash
curl -X POST http://localhost:8000/api/v1/scan \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your_token" \
  -d '{
    "repository_path": "/path/to/your/repository",
    "scan_type": "full",
    "include_patterns": ["*.py", "*.js"],
    "exclude_patterns": ["node_modules/", "tests/"]
  }'
```

**Get Findings**
```bash
curl -X GET http://localhost:8000/api/v1/findings \
  -H "Authorization: Bearer your_token" \
  -H "Accept: application/json"
```

### Response Examples

**Scan Response**
```json
{
  "scan_id": "abc123",
  "status": "completed",
  "start_time": "2024-01-15T10:30:00Z",
  "end_time": "2024-01-15T10:32:15Z",
  "repository": "/path/to/your/repository",
  "files_scanned": 42,
  "lines_analyzed": 12500,
  "findings": {
    "critical": 2,
    "high": 8,
    "medium": 10,
    "low": 3
  },
  "security_score": 85
}
```

## Database

### Schema Overview

```mermaid
erDiagram
    REPOSITORIES ||--o{ SCANS : "has"
    SCANS ||--o{ FINDINGS : "contains"
    FINDINGS ||--o{ FINDING_DETAILS : "has"

    REPOSITORIES {
        string id PK
        string name
        string path
        string git_url
        timestamp created_at
        timestamp updated_at
    }

    SCANS {
        string id PK
        string repository_id FK
        string status
        timestamp start_time
        timestamp end_time
        int files_scanned
        int lines_analyzed
        int security_score
        json summary
    }

    FINDINGS {
        string id PK
        string scan_id FK
        string rule_id
        string severity
        string title
        string file_path
        int line_number
        string status
        timestamp created_at
    }

    FINDING_DETAILS {
        string id PK
        string finding_id FK
        string description
        string vulnerable_code
        string recommendation
        json metadata
    }
```

### Database Management

```bash
# Create database backup
docker-compose exec database pg_dump -U security_auditor security_auditor > backup.sql

# Restore database
docker-compose exec database psql -U security_auditor security_auditor < backup.sql

# Access database console
docker-compose exec database psql -U security_auditor -d security_auditor

# Run database migrations
# (Add migration scripts to backend/database/migrations/)
```

## Testing

### Running Tests

```bash
# Run all tests
cd backend
pytest tests/ -v

# Run specific test
pytest tests/test_scanner.py::test_repository_scanner -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Frontend tests
cd frontend
npm test
```

### Test Structure

```
tests/
├── test_scanner.py          # Scanner module tests
├── test_analyzer.py         # Analyzer tests
├── test_api.py              # API endpoint tests
└── test_integration.py      # Integration tests
```

### Writing Tests

```python
# Example test case
def test_sql_injection_detection():
    """Test SQL injection detection"""
    analyzer = PythonAnalyzer()
    vulnerable_code = '''
    import sqlite3
    user_input = request.args.get('user')
    conn = sqlite3.connect('db.sqlite')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = '" + user_input + "'")
    '''

    findings = analyzer.analyze_file('test.py', vulnerable_code)
    assert len(findings) == 1
    assert findings[0].rule_id == 'PY001'  # SQL Injection rule
    assert findings[0].severity == SeverityLevel.CRITICAL
```

## Security Considerations

### Application Security

- **Authentication**: JWT-based authentication for API endpoints
- **Authorization**: Role-based access control (RBAC)
- **Input Validation**: Comprehensive validation for all API inputs
- **Rate Limiting**: Protection against brute force attacks
- **CORS**: Proper Cross-Origin Resource Sharing configuration

### Data Security

- **Encryption**: All sensitive data encrypted at rest
- **Secrets Management**: Environment variables for credentials
- **Database Security**: SSL connections, proper user permissions
- **Audit Logging**: Comprehensive logging of security events

### Deployment Security

- **Container Security**: Minimal base images, regular updates
- **Network Security**: Proper firewall rules and network segmentation
- **Secret Management**: Use Docker secrets or vault integration
- **Image Scanning**: Regular vulnerability scanning of containers

## Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| **Port conflicts** | Change ports in docker-compose.yml or stop conflicting services |
| **Database connection failed** | Verify DB credentials and container status with `docker-compose ps` |
| **Frontend not loading** | Check browser console, verify API URL in frontend config |
| **Slow performance** | Increase Docker resource limits, check Redis connection |
| **Memory errors** | Increase container memory limits, optimize scan parameters |

### Debugging Commands

```bash
# Check container logs
docker-compose logs backend

# Inspect container resources
docker stats

# Test database connection
docker-compose exec backend python -c "
import psycopg2
conn = psycopg2.connect(
    host='database',
    database='security_auditor',
    user='security_auditor',
    password='secure_password'
)
print('Database connection successful')
conn.close()
"

# Test Redis connection
docker-compose exec backend python -c "
import redis
r = redis.Redis(host='redis', port=6379, db=0)
print('Redis connection successful:', r.ping())
"
```

### Error Reference

| Error Code | Description | Solution |
|------------|-------------|----------|
| `SCAN_001` | Invalid repository path | Verify path exists and is accessible |
| `AUTH_001` | Invalid API token | Check token and authentication headers |
| `DB_001` | Database connection failed | Verify database service is running |
| `PARSE_001` | Syntax error in source code | Fix syntax errors in scanned files |
| `RATE_001` | Rate limit exceeded | Wait and retry, or increase rate limits |

## Contributing

### Contribution Guidelines

1. **Fork the repository** and create your branch from `main`
2. **Install development dependencies** as described above
3. **Follow coding standards**:
   - Python: PEP 8, Black formatting
   - JavaScript: ESLint, Prettier
4. **Write comprehensive tests** for new features
5. **Update documentation** for any changes
6. **Submit a pull request** with clear description

### Development Standards

```bash
# Python code formatting
black .
flake8 .
mypy .

# JavaScript code formatting
npm run lint
npm run format

# Test coverage
pytest --cov=app --cov-report=html --cov-fail-under=80
```

### Pull Request Process

1. Ensure all tests pass
2. Update documentation if needed
3. Include screenshots for UI changes
4. Reference related issues in PR description
5. Request review from maintainers

## License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

### License Summary

- **Permission**: Commercial use, modification, distribution, private use
- **Limitations**: Liability, warranty
- **Conditions**: License and copyright notice must be included

## Support

### Getting Help

- **Documentation**: Comprehensive docs in the `/docs` directory
- **Issues**: Report bugs and feature requests on GitHub
- **Community**: Join our discussion forums
- **Contact**: security@aiauditor.com

### Professional Support

For enterprise support, custom integrations, or security consulting:

- **Email**: enterprise@aiauditor.com
- **Website**: https://aiauditor.com/enterprise
- **Phone**: +1 (555) 123-4567

## Roadmap

### Upcoming Features

- **Multi-language Support**: JavaScript, TypeScript, Java analysis
- **AI-Powered Analysis**: Machine learning for pattern detection
- **CI/CD Integration**: GitHub Actions, GitLab CI plugins
- **Advanced Reporting**: PDF/Excel export with custom templates
- **Real-time Monitoring**: Continuous security monitoring

### Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2024-01-15 | Initial release with Python analysis |
| 1.1.0 | 2024-02-20 | Added Docker support and improved UI |
| 1.2.0 | 2024-03-10 | Enhanced vulnerability detection rules |
| 2.0.0 | 2024-06-01 | Major architecture refactoring (current) |

## Acknowledgements

- **OWASP**: For comprehensive security guidelines
- **Python Software Foundation**: For the Python programming language
- **React Team**: For the excellent frontend framework
- **Docker Team**: For containerization technology
- **All Contributors**: For their valuable contributions

---

**© 2026 AI Security Auditor. All rights reserved.**

Built with ❤️ by the open-source community for secure software development.