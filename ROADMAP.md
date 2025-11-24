# Production Readiness Roadmap

## Overview

This document outlines the complete roadmap to transform the JSON Data Visualizer backend from a prototype into a production-ready API. The implementation is divided into 3 phases spanning approximately 9 weeks.

---

## Phase 1: Critical Fixes & Foundation (Weeks 1-3)

### 1.1 Fix Critical Bugs (Week 1)

#### Database Model Fixes
- [ ] **TableColumn.py** - Fix foreign key reference
  - Current: `project_id = Column(UUID(as_uuid=True), ForeignKey("inferred_tables.id"))`
  - Fix: Should reference `table_id` to `inferred_tables.id` and `project_id` separately
  - Impact: Critical - prevents proper column tracking

- [ ] **TableColumn.py** - Fix default values
  - Current: `is_primary_key = Column(Boolean, default=True)`
  - Fix: `is_primary_key = Column(Boolean, default=False)`
  - Current: `is_foreign_key = Column(Boolean, default=True)`
  - Fix: `is_foreign_key = Column(Boolean, default=False)`
  - Impact: High - incorrect schema generation

- [ ] **InferredTable.py** - Fix project_id foreign key
  - Current: `project_id = Column(String, nullable=False)` (no FK)
  - Fix: `project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))`
  - Impact: Critical - referential integrity

#### Service Layer Fixes
- [ ] **SchemaInferenceService** - Fix typo in _relationships
  - Location: `_process_object()` method, line 30
  - Current: `self._relationshps.append(...)`
  - Fix: `self._relationships.append(...)`
  - Impact: High - causes runtime error

- [ ] **SchemaInferenceService** - Fix UUID instantiation
  - Current: `id=uuid.uuid4` (missing parentheses)
  - Fix: `id=uuid.uuid4()`
  - Locations: Multiple places in `_save()` method
  - Impact: Critical - prevents data persistence

- [ ] **SchemaInferenceService** - Fix relationship type typo
  - Current: `self._relationships.append((table_name, child_table, "ont_to_many"))`
  - Fix: `self._relationships.append((table_name, child_table, "one_to_many"))`
  - Impact: High - incorrect relationship tracking

- [ ] **SchemaInferenceService** - Fix attribute typo
  - Current: `projec_id=self.project_id`
  - Fix: `project_id=self.project_id`
  - Impact: Critical - prevents relationship creation

#### API Endpoint Fixes
- [ ] Validate error handling in `inference.py`
- [ ] Add HTTPException for all error cases
- [ ] Ensure proper status codes (400, 404, 500)

### 1.2 Implement Authentication System (Week 2)

#### User Model Enhancement
- [ ] Add `is_active` field to User model
- [ ] Add `last_login` timestamp
- [ ] Add unique constraint on email

#### Authentication Endpoints
- [ ] `POST /auth/register`
  - Endpoint: `/api/v1/auth/register`
  - Request: `{email: str, password: str}`
  - Response: `{user_id: UUID, email: str, created_at: datetime}`
  - Hash password using passlib[bcrypt]

- [ ] `POST /auth/login`
  - Endpoint: `/api/v1/auth/login`
  - Request: `{email: str, password: str}`
  - Response: `{access_token: str, refresh_token: str, token_type: "bearer"}`
  - Generate JWT tokens

- [ ] `POST /auth/refresh`
  - Endpoint: `/api/v1/auth/refresh`
  - Request: `{refresh_token: str}`
  - Response: `{access_token: str, token_type: "bearer"}`

- [ ] `POST /auth/logout`
  - Endpoint: `/api/v1/auth/logout`
  - Response: `{status: "logged_out"}`

#### JWT Middleware
- [ ] Create JWT dependency for FastAPI
- [ ] Implement token validation
- [ ] Add token expiration handling
- [ ] Implement refresh token rotation

### 1.3 Enhance Error Handling (Week 2-3)

#### Custom Exception Classes
```python
# app/core/exceptions.py
- SchemaInferenceError - Schema inference failures
- ProjectNotFoundError - Project lookup failures
- JSONInputNotFoundError - JSON input lookup failures
- InvalidUUIDError - Invalid UUID format
- ValidationError - Request validation failures
- AuthenticationError - Auth failures
- AuthorizationError - Permission denied
```

#### Global Exception Handlers
- [ ] Implement `@app.exception_handler()` for each custom exception
- [ ] Add logging for all exceptions
- [ ] Return consistent error response format:
  ```json
  {
    "error": "error_code",
    "message": "Human readable message",
    "details": {...},
    "timestamp": "2025-11-23T10:30:00Z",
    "request_id": "uuid"
  }
  ```

#### Logging Setup
- [ ] Configure Python logging with JSON format
- [ ] Add request/response logging middleware
- [ ] Log all exceptions with stack traces
- [ ] Create separate log files for different levels

### 1.4 Request/Response Validation (Week 3)

#### Pydantic Schemas
- [ ] `UserRegisterRequest` - Validate email format, password strength
- [ ] `UserLoginRequest` - Validate required fields
- [ ] `SchemaInferenceRequest` - Validate JSON structure, project_id format
- [ ] Add max length constraints
- [ ] Add custom validators for email, UUID, etc.

#### Request Size Limits
- [ ] Set max JSON payload size (10MB default)
- [ ] Validate nested object depth (max 10 levels)
- [ ] Validate array sizes

#### Response Models
- [ ] `SuccessResponse[T]` - Generic success wrapper
- [ ] `ErrorResponse` - Standardized error format
- [ ] `PaginatedResponse[T]` - For list endpoints

---

## Phase 2: Core Features & Testing (Weeks 4-6)

**Reference:** See [API_SPECIFICATION.md](./API_SPECIFICATION.md) for complete endpoint details

### 2.1 Authentication & Schema Parsing (Week 4)

#### Authentication Endpoints (Continued from Phase 1)
- [ ] `POST /api/v1/auth/register` - Register new user
- [ ] `POST /api/v1/auth/login` - Login user
- [ ] `GET /api/v1/auth/me` - Get current user
- [ ] `POST /api/v1/auth/logout` - Logout user
- [ ] `POST /api/v1/auth/refresh` - Refresh token

#### Schema Parsing & Generation Endpoints
- [ ] `POST /api/v1/schema/parse-json` - Parse JSON and infer schema
  - Validate JSON structure
  - Auto-detect tables and columns
  - Detect relationships (one-to-one, one-to-many)
  - Return table definitions with columns
  
- [ ] `POST /api/v1/schema/generate-er` - Generate ERD from schema
  - Create entity relationship diagram
  - Return Mermaid diagram format
  - Return JSON representation for UI
  
- [ ] `POST /api/v1/schema/save` - Save schema to database
  - Persist inferred tables
  - Create table records
  - Create column records
  - Create relationship records

### 2.2 Table & Project Management (Week 4-5)

#### Project Management Endpoints
- [ ] `POST /api/v1/projects/create` - Create new project
- [ ] `GET /api/v1/projects` - List user projects
- [ ] `GET /api/v1/projects/{id}` - Get project with full schema
- [ ] `PUT /api/v1/projects/{id}` - Update project details
- [ ] `DELETE /api/v1/projects/{id}` - Delete project

#### Database Table Management Endpoints
- [ ] `GET /api/v1/tables` - List all tables for project
- [ ] `POST /api/v1/tables/create` - Create new table dynamically
  - Define columns with types
  - Set constraints (PK, FK, NOT NULL, UNIQUE)
  - Define relationships
  
- [ ] `POST /api/v1/tables/update` - Alter table schema
  - Add columns
  - Modify column properties
  - Drop columns
  - Update constraints
  
- [ ] `DELETE /api/v1/tables/{id}` - Drop table
  - Handle cascading deletes
  - Remove relationships

### 2.3 CRUD Simulation & Operations (Week 5-6)

#### CRUD Simulation Endpoints (Animation Engine)
- [ ] `POST /api/v1/simulate/select` - Simulate SELECT query
  - Show table scan
  - Show filter application
  - Show JOIN operations
  - Show projection
  - Return animation steps and results
  
- [ ] `POST /api/v1/simulate/insert` - Simulate INSERT operation
  - Show validation steps
  - Show constraint checking
  - Show row allocation
  - Show index updates
  - Return inserted record ID
  
- [ ] `POST /api/v1/simulate/update` - Simulate UPDATE operation
  - Show row lookup
  - Show change validation
  - Show update execution
  - Show affected rows
  
- [ ] `POST /api/v1/simulate/delete` - Simulate DELETE operation
  - Show row lookup
  - Check foreign key constraints
  - Show deletion steps
  - Return affected rows

#### Real Database Operations Endpoints
- [ ] `POST /api/v1/data/{table}` - Insert real record
- [ ] `GET /api/v1/data/{table}` - Query real data with filters
- [ ] `PUT /api/v1/data/{table}/{id}` - Update record
- [ ] `DELETE /api/v1/data/{table}/{id}` - Delete record

#### Animation & Logging Endpoints
- [ ] `GET /api/v1/animation/steps/{id}` - Fetch simulation steps for replay
- [ ] `POST /api/v1/animation/save` - Save animation for later viewing
- [ ] `GET /api/v1/logs/{project_id}` - List all operation logs
- [ ] `POST /api/v1/logs/save` - Save operation log entry

### 2.4 Export/Import & Admin (Week 5-6)

#### Export/Import Endpoints
- [ ] `GET /api/v1/export/schema/{project_id}` - Export schema as JSON
- [ ] `GET /api/v1/export/erd/{project_id}` - Export ERD as SVG
- [ ] `POST /api/v1/import/schema` - Import schema from JSON

#### Admin Endpoints
- [ ] `GET /api/v1/admin/projects` - List all projects (admin only)
- [ ] `GET /api/v1/admin/users` - List all users (admin only)

### 2.5 Comprehensive Testing (Week 5-6)

### 2.5 Comprehensive Testing (Week 5-6)

#### Unit Tests
- [ ] Test schema parsing and inference logic
- [ ] Test type mapping for all data types
- [ ] Test validation logic for all endpoints
- [ ] Test database operations (create, read, update, delete)
- [ ] Test error handling and edge cases
- [ ] Target: 80%+ code coverage

#### Integration Tests
- [ ] Test authentication flow (register, login, logout)
- [ ] Test complete project workflow (create, schema parse, save, query)
- [ ] Test CRUD simulation engine animations
- [ ] Test real database operations
- [ ] Test export/import functionality
- [ ] Test error scenarios and constraints
- [ ] Test concurrent operations

#### Test Structure
```
backend/
├── tests/
│   ├── __init__.py
│   ├── conftest.py (pytest fixtures)
│   ├── test_auth.py
│   ├── test_schema_parsing.py
│   ├── test_projects.py
│   ├── test_tables.py
│   ├── test_crud_simulation.py
│   ├── test_data_operations.py
│   ├── test_export_import.py
│   └── test_error_handling.py
```

#### Testing Tools
- [ ] pytest - Test framework
- [ ] pytest-cov - Coverage reporting
- [ ] pytest-asyncio - Async test support
- [ ] httpx - HTTP client for API testing
- [ ] SQLAlchemy test fixtures
- [ ] Factory fixtures for test data

#### Coverage Targets
- [ ] Services: 85%+ coverage
- [ ] Endpoints: 80%+ coverage
- [ ] Database operations: 90%+ coverage
- [ ] Overall: 80%+ coverage
- [ ] Test database transactions

#### Test Structure
```
backend/
├── tests/
│   ├── __init__.py
│   ├── conftest.py (pytest fixtures)
│   ├── test_auth.py
│   ├── test_projects.py
│   ├── test_schema_inference.py
│   ├── test_sql_generation.py
│   └── test_error_handling.py
```

#### Testing Tools
- [ ] pytest - Test framework
- [ ] pytest-cov - Coverage reporting
- [ ] pytest-asyncio - Async test support
- [ ] httpx - HTTP client for API testing
- [ ] SQLAlchemy test fixtures

---

## Phase 3: Production Readiness (Weeks 7-9)

### 3.1 DevOps & Deployment (Week 7)

#### Docker Configuration
- [ ] Create `Dockerfile` with multi-stage build
  ```dockerfile
  # Stage 1: Build
  FROM python:3.11-slim as builder
  # Install dependencies
  
  # Stage 2: Runtime
  FROM python:3.11-slim
  # Copy from builder
  # Run application
  ```

- [ ] Create `docker-compose.yml` for local development
  - PostgreSQL service
  - Redis service
  - FastAPI service
  - pgAdmin for database management

- [ ] Create `.dockerignore`
- [ ] Create `.env.example` template
- [ ] Environment-specific configs (.env.dev, .env.prod, .env.staging)

#### Configuration Management
- [ ] Separate config classes per environment
- [ ] Use environment variables for sensitive data
- [ ] Implement config validation on startup
- [ ] Create config documentation

#### Database Setup
- [ ] Automated migration on container startup
- [ ] Connection pooling configuration
- [ ] Backup strategies
- [ ] Database initialization scripts

### 3.2 Monitoring & Logging (Week 8)

#### Logging Infrastructure
- [ ] Structured JSON logging with python-json-logger
- [ ] Request/response logging middleware
- [ ] Exception logging with context
- [ ] Separate log levels per module
- [ ] Log rotation configuration

#### Metrics & Monitoring
- [ ] Prometheus metrics with prometheus-client
  - Request count by endpoint
  - Request duration by endpoint
  - Error count by type
  - Database query performance
  - Cache hit/miss rates

- [ ] Health check endpoint
  - Database connectivity
  - Redis connectivity
  - Disk space
  - Memory usage

- [ ] Endpoint instrumentation
  ```python
  @router.get("/health")
  async def health_check():
      return {
          "status": "healthy",
          "database": check_db(),
          "redis": check_redis(),
          "timestamp": datetime.utcnow()
      }
  ```

#### Monitoring Setup
- [ ] Prometheus scrape configuration
- [ ] Grafana dashboard templates
- [ ] Alert rules (CPU, Memory, Error rate)
- [ ] Log aggregation (ELK stack optional)

### 3.3 Performance Optimization (Week 8)

#### Database Optimization
- [ ] Add database indexes on frequently queried columns
  - `projects.user_id`
  - `json_inputs.project_id`
  - `inferred_tables.project_id`
  - `table_columns.table_id`

- [ ] Implement connection pooling
- [ ] Add query caching
- [ ] Implement pagination for list endpoints

#### API Optimization
- [ ] Implement async/await on all endpoints
- [ ] Add response compression (gzip)
- [ ] Implement request/response caching with Redis
- [ ] Add rate limiting per user

#### Caching Strategy
- [ ] Cache project data (TTL: 1 hour)
- [ ] Cache schema information (TTL: 30 minutes)
- [ ] Cache session data (TTL: 1 day)
- [ ] Implement cache invalidation on updates

### 3.4 Security Hardening (Week 8-9)

#### Rate Limiting
- [ ] Implement SlowAPI for rate limiting
- [ ] Configure per-endpoint limits
  - Login: 5 attempts/minute
  - Register: 10 attempts/hour
  - General API: 100 requests/minute
  - Upload: 10 requests/hour

#### Input Sanitization
- [ ] SQL injection prevention (parameterized queries - already using SQLAlchemy)
- [ ] XSS prevention (output encoding)
- [ ] CSRF token validation (for POST/PUT/DELETE)
- [ ] NoSQL injection prevention

#### CORS Hardening
- [ ] Restrict allowed origins to frontend domain
- [ ] Define allowed methods per endpoint
- [ ] Restrict allowed headers
- [ ] Handle preflight requests

#### Additional Security
- [ ] Add security headers middleware
  - Content-Security-Policy
  - X-Content-Type-Options
  - X-Frame-Options
  - Strict-Transport-Security

- [ ] Implement request signing
- [ ] Add API key authentication option
- [ ] Implement OAuth2 for third-party apps

### 3.5 CI/CD Pipeline (Week 9)

#### GitHub Actions Workflow
```yaml
name: Tests & Deploy
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - Checkout code
      - Set up Python 3.11
      - Install dependencies
      - Run linting (flake8, black)
      - Run type checking (mypy)
      - Run unit tests
      - Run integration tests
      - Upload coverage
  
  deploy:
    needs: test
    if: github.branch == 'main'
    runs-on: ubuntu-latest
    steps:
      - Build Docker image
      - Push to registry
      - Deploy to production
```

#### Code Quality Tools
- [ ] Black - Code formatting
- [ ] Flake8 - Linting
- [ ] isort - Import sorting
- [ ] mypy - Type checking
- [ ] bandit - Security checking

#### Pre-commit Hooks
- [ ] Auto-format code
- [ ] Run linters
- [ ] Run type checker
- [ ] Run basic tests

### 3.6 Documentation (Week 9)

#### API Documentation
- [ ] Update OpenAPI/Swagger schema
- [ ] Add endpoint descriptions
- [ ] Document request/response examples
- [ ] Add authentication requirements
- [ ] Document error codes

#### Developer Documentation
- [ ] Setup guide
- [ ] Architecture overview
- [ ] Development workflow
- [ ] Testing guide
- [ ] Deployment instructions

#### Operations Documentation
- [ ] Deployment guide
- [ ] Configuration reference
- [ ] Troubleshooting guide
- [ ] Monitoring guide
- [ ] Backup/recovery procedures

---

## Implementation Checklist

### Phase 1 Progress
- [ ] Week 1: All critical bugs fixed
- [ ] Week 2: Auth system implemented
- [ ] Week 3: Error handling & validation complete

### Phase 2 Progress
- [ ] Week 4: CRUD operations implemented
- [ ] Week 5: SQL generation & testing setup
- [ ] Week 6: Test coverage 80%+

### Phase 3 Progress
- [ ] Week 7: Docker & deployment ready
- [ ] Week 8: Monitoring & performance optimized
- [ ] Week 9: CI/CD & documentation complete

---

## Success Criteria

### Code Quality
- [ ] 80%+ test coverage
- [ ] All type hints implemented
- [ ] Zero critical security issues
- [ ] Zero linting errors

### Performance
- [ ] API response time < 200ms (p95)
- [ ] Database queries < 100ms (p95)
- [ ] 0 unhandled exceptions in production

### Security
- [ ] All endpoints require authentication (except health/docs)
- [ ] No hardcoded credentials
- [ ] All inputs validated
- [ ] Rate limiting active

### Reliability
- [ ] 99.9% uptime target
- [ ] Automated backups
- [ ] Health checks passing
- [ ] Error alerts configured

---

## Resource Requirements

### Team
- 1 Backend Developer (Full-time)
- 1 DevOps Engineer (0.5 FTE)
- 1 QA Engineer (0.5 FTE)

### Infrastructure
- PostgreSQL 14+
- Redis 7+
- Docker & Docker Compose
- GitHub Actions (or equivalent CI/CD)

### Tools & Services
- Prometheus (monitoring)
- Grafana (dashboards)
- GitHub (version control)
- PyPI (dependencies)

---

## Risk Mitigation

| Risk                      | Impact   | Mitigation                         |
| ------------------------- | -------- | ---------------------------------- |
| Database migration issues | High     | Test migrations in staging first   |
| Performance degradation   | High     | Load test before production        |
| Security vulnerabilities  | Critical | Security audit before launch       |
| Data loss                 | Critical | Automated backups & recovery tests |
| Deployment failures       | High     | Blue-green deployment strategy     |

---

## Dependencies & Version Pins

When implementing, ensure these versions are used:

```
fastapi>=0.121.3
uvicorn[standard]>=0.38.0
sqlalchemy>=2.0.44
psycopg2-binary>=2.9.11
alembic>=1.17.2
pydantic>=2.12.4
pydantic-settings>=2.12.0
python-dotenv>=1.2.1
passlib[bcrypt]>=1.7.4
python-jose[cryptography]>=3.5.0
redis>=7.1.0
rq>=2.6.1
python-multipart>=0.0.20
pytest>=7.4.0
pytest-cov>=4.1.0
pytest-asyncio>=0.21.0
httpx>=0.24.0
slowapi>=0.1.8
python-json-logger>=2.0.7
prometheus-client>=0.17.1
```

---

**Last Updated:** November 23, 2025  
**Status:** Ready for Implementation  
**Next Review:** After Phase 1 Completion
