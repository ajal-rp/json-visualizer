# API Quick Reference Card

## Base URL
```
http://localhost:8000/api/v1
```

## Authentication Header
```
Authorization: Bearer <jwt_token>
```

---

## 1️⃣ Authentication (5 endpoints)

| Method | Endpoint | Auth | Returns |
|--------|----------|------|---------|
| POST | `/auth/register` | ❌ | `{id, email, token, ...}` |
| POST | `/auth/login` | ❌ | `{token, refresh_token, user}` |
| GET | `/auth/me` | ✅ | `{id, email, name, ...}` |
| POST | `/auth/logout` | ✅ | `{message}` |
| POST | `/auth/refresh` | ❌ | `{token, token_type}` |

---

## 2️⃣ Schema Operations (3 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | `/schema/parse-json` | ✅ | Parse JSON → infer tables |
| POST | `/schema/generate-er` | ✅ | Create ERD diagram |
| POST | `/schema/save` | ✅ | Save schema to DB |

---

## 3️⃣ Tables Management (4 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/tables` | ✅ | List all tables |
| POST | `/tables/create` | ✅ | Create table |
| POST | `/tables/update` | ✅ | Modify table |
| DELETE | `/tables/{id}` | ✅ | Drop table |

---

## 4️⃣ CRUD Simulation (4 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | `/simulate/select` | ✅ | Simulate SELECT with animation |
| POST | `/simulate/insert` | ✅ | Simulate INSERT with animation |
| POST | `/simulate/update` | ✅ | Simulate UPDATE with animation |
| POST | `/simulate/delete` | ✅ | Simulate DELETE with animation |

**Returns:** `{steps: [...], result: [...], execution_time_ms}`

---

## 5️⃣ Projects (4 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | `/projects/create` | ✅ | Create project |
| GET | `/projects` | ✅ | List user projects |
| GET | `/projects/{id}` | ✅ | Get project details |
| DELETE | `/projects/{id}` | ✅ | Delete project |

---

## 6️⃣ Animation (2 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/animation/steps/{id}` | ✅ | Get simulation steps |
| POST | `/animation/save` | ✅ | Save animation |

---

## 7️⃣ Data Operations (4 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| POST | `/data/{table}` | ✅ | Insert record |
| GET | `/data/{table}` | ✅ | Query records |
| PUT | `/data/{table}/{id}` | ✅ | Update record |
| DELETE | `/data/{table}/{id}` | ✅ | Delete record |

---

## 8️⃣ Export/Import (3 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/export/schema/{projectId}` | ✅ | Export as JSON |
| GET | `/export/erd/{projectId}` | ✅ | Export as SVG |
| POST | `/import/schema` | ✅ | Import from JSON |

---

## 9️⃣ Logs (2 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/logs/{projectId}` | ✅ | List operation logs |
| POST | `/logs/save` | ✅ | Save log entry |

---

## 🔟 Admin (2 endpoints)

| Method | Endpoint | Auth | Purpose |
|--------|----------|------|---------|
| GET | `/admin/projects` | ✅ | List all projects |
| GET | `/admin/users` | ✅ | List all users |

**Required:** Admin token only

---

## Common Response Codes

| Code | Meaning | Example |
|------|---------|---------|
| 200 | OK | Query successful |
| 201 | Created | Resource created |
| 400 | Bad Request | Invalid input |
| 401 | Unauthorized | Missing/invalid token |
| 403 | Forbidden | No permission |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Duplicate/constraint error |
| 500 | Server Error | Unexpected error |

---

## Error Response Format

```json
{
  "error": "invalid_input",
  "message": "Email already registered",
  "details": {
    "field": "email"
  },
  "timestamp": "2025-11-23T10:30:00Z",
  "request_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

---

## Example: Complete Workflow

### 1. Register User
```bash
POST /api/v1/auth/register
{
  "email": "user@example.com",
  "password": "SecurePass123",
  "name": "John Doe"
}
```

### 2. Login
```bash
POST /api/v1/auth/login
{
  "email": "user@example.com",
  "password": "SecurePass123"
}
# Returns: {token, refresh_token, user}
```

### 3. Create Project
```bash
POST /api/v1/projects/create
Authorization: Bearer <token>
{
  "name": "My Database",
  "description": "Test project"
}
# Returns: {id, name, description, ...}
```

### 4. Parse JSON
```bash
POST /api/v1/schema/parse-json
Authorization: Bearer <token>
{
  "json": {
    "users": [
      {"id": 1, "name": "John"}
    ]
  }
}
# Returns: {tables: [...], relations: [...]}
```

### 5. Save Schema
```bash
POST /api/v1/schema/save
Authorization: Bearer <token>
{
  "project_id": "project-id",
  "schema": {
    "tables": [...],
    "relations": [...]
  }
}
# Returns: {id, schema, tables_created, ...}
```

### 6. Simulate Insert
```bash
POST /api/v1/simulate/insert
Authorization: Bearer <token>
{
  "table": "users",
  "payload": {"name": "Jane", "email": "jane@example.com"}
}
# Returns: {steps: [...], inserted_id, execution_time_ms}
```

### 7. Query Data
```bash
GET /api/v1/data/users?project_id=<project_id>
Authorization: Bearer <token>
# Returns: [{id, name, email, ...}, ...]
```

---

## Required Headers

```
Content-Type: application/json
Authorization: Bearer <jwt_token>  (for protected endpoints)
Accept: application/json
```

---

## Pagination

For list endpoints:
```
GET /api/v1/projects?limit=20&offset=0
```

**Default:** limit=20, offset=0

---

## Query Filters

```
GET /api/v1/data/users?filter={"age": {"$gte": 18}}
GET /api/v1/data/users?sort=name:asc
GET /api/v1/data/users?limit=100&offset=0
```

---

## Environment Variables

```bash
# Database
DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/db

# JWT
JWT_SECRET=your-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_EXPIRE_DAYS=7

# Redis
REDIS_URL=redis://localhost:6379

# App
APP_ENV=development|production
DEBUG=true|false
LOG_LEVEL=DEBUG|INFO|WARNING|ERROR
```

---

**Quick Reference Version:** 1.0  
**Last Updated:** November 23, 2025  
**Full Reference:** See API_SPECIFICATION.md
