# Database Schema & Migration Guide

## Overview

This document provides the complete database schema for the JSON Data Visualizer application, including all tables, relationships, constraints, and migration scripts.

---

## Current Database State

**Database Engine:** PostgreSQL 12+  
**Current Schema Version:** 2 (a96b25945296)  
**Migration Tool:** Alembic

---

## Database Tables

### 1. Users Table
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_users_email ON users(email);
```

**Python Model:**
```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, default=timezone.utc)
```

**Fields to Add in Phase 1:**
```python
is_active = Column(Boolean, default=True)
last_login = Column(DateTime, nullable=True)
created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
```

---

### 2. Projects Table
```sql
CREATE TABLE projects (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_projects_created_at ON projects(created_at);
```

**Python Model:**
```python
class Project(Base):
    __tablename__ = "projects"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    name = Column(String)
    description = Column(String)
    created_at = Column(DateTime, default=timezone.utc)
    updated_at = Column(DateTime, default=timezone.utc)
```

**Required Change:** Add `user_id` foreign key reference

---

### 3. JSON Inputs Table
```sql
CREATE TABLE json_inputs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    raw_json JSONB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_json_inputs_project_id ON json_inputs(project_id);
CREATE INDEX idx_json_inputs_created_at ON json_inputs(created_at);
```

**Python Model:**
```python
class JSONInput(Base):
    __tablename__ = "json_inputs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    raw_json = Column(JSONB)
    created_at = Column(DateTime, default=timezone.utc)
    updated_at = Column(DateTime, default=timezone.utc)
```

---

### 4. Inferred Tables Table
```sql
CREATE TABLE inferred_tables (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    table_name VARCHAR(255) NOT NULL,
    is_join_table BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_inferred_tables_project_id ON inferred_tables(project_id);
CREATE UNIQUE INDEX idx_inferred_tables_name ON inferred_tables(project_id, table_name);
```

**Python Model (FIXED):**
```python
class InferredTable(Base):
    __tablename__ = "inferred_tables"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"), nullable=False)
    table_name = Column(String)  # ADD THIS FIELD
    is_join_table = Column(Boolean, default=False)
    created_at = Column(DateTime, default=timezone.utc)
    updated_at = Column(DateTime, default=timezone.utc)
```

**Required Changes:**
- Change `project_id` from `String` to `UUID` with FK
- Add `table_name` field
- Add proper constraints

---

### 5. Table Columns Table
```sql
CREATE TABLE table_columns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    table_id UUID NOT NULL REFERENCES inferred_tables(id) ON DELETE CASCADE,
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    column_name VARCHAR(255) NOT NULL,
    data_type VARCHAR(50) NOT NULL,
    is_primary_key BOOLEAN DEFAULT FALSE,
    is_foreign_key BOOLEAN DEFAULT FALSE,
    references_table VARCHAR(255),
    references_column VARCHAR(255),
    nullable BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_table_columns_table_id ON table_columns(table_id);
CREATE INDEX idx_table_columns_project_id ON table_columns(project_id);
```

**Python Model (FIXED):**
```python
class TableColumn(Base):
    __tablename__ = "table_columns"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    table_id = Column(UUID(as_uuid=True), ForeignKey("inferred_tables.id"))  # FIXED
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    column_name = Column(String)
    data_type = Column(String)
    is_primary_key = Column(Boolean, default=False)  # FIXED: was True
    is_foreign_key = Column(Boolean, default=False)  # FIXED: was True
    references_table = Column(String)
    references_column = Column(String)
    nullable = Column(Boolean, default=True)
    created_at = Column(DateTime, default=timezone.utc)
    updated_at = Column(DateTime, default=timezone.utc)
```

**Required Changes:**
- Change `project_id` FK to reference `inferred_tables` → change to `table_id`
- Change default `is_primary_key` from True to False
- Change default `is_foreign_key` from True to False
- Add `project_id` as separate column for data filtering

---

### 6. Table Relationships Table
```sql
CREATE TABLE table_relationships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    from_table_id UUID NOT NULL REFERENCES inferred_tables(id) ON DELETE CASCADE,
    to_table_id UUID NOT NULL REFERENCES inferred_tables(id) ON DELETE CASCADE,
    relationship_type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_table_relationships_project_id ON table_relationships(project_id);
CREATE INDEX idx_table_relationships_from_table ON table_relationships(from_table_id);
CREATE INDEX idx_table_relationships_to_table ON table_relationships(to_table_id);
```

**Python Model:**
```python
class Relationship(Base):
    __tablename__ = "table_relationships"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    from_table_id = Column(UUID(as_uuid=True))
    to_table_id = Column(UUID(as_uuid=True))
    relationship_type = Column(String)
    created_at = Column(DateTime, default=timezone.utc)
    updated_at = Column(DateTime, default=timezone.utc)
```

---

### 7. Generated SQL Table
```sql
CREATE TABLE generated_sql (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    sql_text TEXT NOT NULL,
    type VARCHAR(50) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_generated_sql_project_id ON generated_sql(project_id);
CREATE INDEX idx_generated_sql_type ON generated_sql(type);
```

**Python Model:**
```python
class GeneratedSQL(Base):
    __tablename__ = "generated_sql"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    sql_text = Column(Text)
    type = Column(String)
    created_at = Column(DateTime, default=timezone.utc)
```

---

### 8. Simulation Logs Table
```sql
CREATE TABLE simulation_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    operation_type VARCHAR(50) NOT NULL,
    animation_steps JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes
CREATE INDEX idx_simulation_logs_project_id ON simulation_logs(project_id);
CREATE INDEX idx_simulation_logs_operation_type ON simulation_logs(operation_type);
CREATE INDEX idx_simulation_logs_created_at ON simulation_logs(created_at);
```

**Python Model:**
```python
class SimulationLog(Base):
    __tablename__ = "simulation_logs"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    project_id = Column(UUID(as_uuid=True), ForeignKey("projects.id"))
    operation_type = Column(String)
    animation_steps = Column(JSONB)
    created_at = Column(DateTime, default=timezone.utc)
    updated_at = Column(DateTime, default=timezone.utc)
```

---

## Database Relationships (ERD)

```
┌─────────────────┐
│     USERS       │
├─────────────────┤
│ id (PK)         │
│ email (UK)      │
│ password_hash   │
│ created_at      │
└────────┬────────┘
         │
         │ 1:N
         ▼
┌─────────────────────────────┐
│      PROJECTS               │
├─────────────────────────────┤
│ id (PK)                     │
│ user_id (FK) ──────┐        │
│ name                │        │
│ description         │        │
│ created_at          │        │
│ updated_at          │        │
└──────┬──────────────┘        │
       │                       │
       │ 1:N (Multiple)        │
       ▼                       │
┌──────────────────┐          │
│ JSON_INPUTS      │          │
├──────────────────┤          │
│ id (PK)          │          │
│ project_id (FK)  │          │
│ raw_json (JSONB) │          │
│ created_at       │          │
└──────────────────┘          │
                              │
       ┌──────────────────────┼──────────────────────┐
       │                      │                      │
       │ 1:N                  │ 1:N                  │ 1:N
       ▼                      ▼                      ▼
┌─────────────────┐   ┌──────────────────┐   ┌──────────────────┐
│ INFERRED_TABLES │   │ GENERATED_SQL    │   │ SIMULATION_LOGS  │
├─────────────────┤   ├──────────────────┤   ├──────────────────┤
│ id (PK)         │   │ id (PK)          │   │ id (PK)          │
│ project_id (FK) │   │ project_id (FK)  │   │ project_id (FK)  │
│ table_name      │   │ sql_text         │   │ operation_type   │
│ is_join_table   │   │ type             │   │ animation_steps  │
│ created_at      │   │ created_at       │   │ created_at       │
└────────┬────────┘   └──────────────────┘   │ updated_at       │
         │                                    └──────────────────┘
         │ 1:N
         ▼
┌──────────────────────┐
│   TABLE_COLUMNS      │
├──────────────────────┤
│ id (PK)              │
│ table_id (FK)  ◄─────┘
│ project_id (FK)
│ column_name
│ data_type
│ is_primary_key
│ is_foreign_key
│ references_table
│ references_column
│ nullable
└──────────────────────┘
         ▲
         │ M:N
         │
┌─────────────────────────┐
│ TABLE_RELATIONSHIPS     │
├─────────────────────────┤
│ id (PK)                 │
│ project_id (FK)         │
│ from_table_id (FK) ─────┘
│ to_table_id (FK) ───────┘
│ relationship_type
│ created_at
└─────────────────────────┘
```

---

## Migration Steps

### Current Issues
1. ⚠️ `Projects` missing `user_id` field
2. ⚠️ `InferredTable.project_id` is String instead of UUID FK
3. ⚠️ `TableColumn.project_id` references wrong table
4. ⚠️ `TableColumn` defaults for booleans are wrong

### Migration Plan

**Step 1:** Create new migration for Project.user_id
```bash
alembic revision --autogenerate -m "add_user_id_to_projects"
```

**Step 2:** Create migration for InferredTable fixes
```bash
alembic revision --autogenerate -m "fix_inferred_table_project_id"
```

**Step 3:** Create migration for TableColumn fixes
```bash
alembic revision --autogenerate -m "fix_table_column_schema"
```

**Step 4:** Apply all migrations
```bash
alembic upgrade head
```

---

## Alembic Configuration

### Migration History
```
eecdae0805ed → Initial schema (8 tables)
a96b25945296 → Updated table column model (current)
```

### Migration File Structure
```
alembic/
├── env.py                    # Alembic environment config
├── script.py.mako            # Migration template
└── versions/
    ├── eecdae0805ed_init.py  # Initial schema
    └── a96b25945296_updated_table_column_model.py
```

---

## Performance Optimization

### Recommended Indexes
```sql
-- Already created
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_projects_user_id ON projects(user_id);
CREATE INDEX idx_json_inputs_project_id ON json_inputs(project_id);
CREATE INDEX idx_inferred_tables_project_id ON inferred_tables(project_id);
CREATE INDEX idx_table_columns_table_id ON table_columns(table_id);
CREATE INDEX idx_table_relationships_project_id ON table_relationships(project_id);

-- To add
CREATE INDEX idx_projects_created_at ON projects(created_at);
CREATE INDEX idx_json_inputs_created_at ON json_inputs(created_at);
CREATE INDEX idx_generated_sql_type ON generated_sql(type);
CREATE INDEX idx_simulation_logs_created_at ON simulation_logs(created_at);
```

### Query Optimization Tips
1. Always filter by `project_id` for multi-tenant queries
2. Use `LIMIT` with pagination for list queries
3. Avoid N+1 queries by using eager loading
4. Consider caching frequently accessed projects

---

## Backup & Recovery

### Daily Backup
```bash
pg_dump -U postgres -h localhost jsonviz > backup_$(date +%Y%m%d).sql
```

### Restore Backup
```bash
psql -U postgres -h localhost jsonviz < backup_20251123.sql
```

### Verify Database Integrity
```bash
psql -U postgres -h localhost jsonviz -c "ANALYZE;"
```

---

## Connection Pooling

### SQLAlchemy Configuration
```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,           # Size of connection pool
    max_overflow=40,        # Max overflow connections
    pool_recycle=3600,      # Recycle connections after 1 hour
    pool_pre_ping=True,     # Verify connections are alive
    echo=False              # Set to True for SQL logging
)
```

---

## Data Retention Policy

| Table | Retention | Action |
|-------|-----------|--------|
| simulation_logs | 90 days | Archive to backup |
| generated_sql | 1 year | Archive to backup |
| json_inputs | 2 years | Archive to backup |
| Projects | Keep | Only delete on user request |
| Users | Keep | Only delete on user request |

---

## Database Monitoring

### Key Metrics to Monitor
```sql
-- Table size
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) 
FROM pg_tables 
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Index usage
SELECT schemaname, tablename, indexname, idx_scan 
FROM pg_stat_user_indexes 
ORDER BY idx_scan DESC;

-- Slow queries
SELECT query, mean_time, calls 
FROM pg_stat_statements 
ORDER BY mean_time DESC LIMIT 10;
```

---

## Troubleshooting

### Issue: Foreign Key Constraint Error
**Cause:** Trying to reference non-existent parent record  
**Solution:** Ensure parent record exists before creating child records

### Issue: JSONB Query Slow
**Cause:** Missing JSONB indexes  
**Solution:** Create GIN index on JSONB columns:
```sql
CREATE INDEX idx_json_inputs_raw_json ON json_inputs USING GIN (raw_json);
```

### Issue: Migration Fails
**Cause:** Schema mismatch between models and database  
**Solution:** Check alembic history and rollback if needed:
```bash
alembic downgrade -1  # Rollback last migration
alembic history       # View migration history
```

---

**Last Updated:** November 23, 2025  
**Database Engine:** PostgreSQL 12+  
**Alembic Version:** 1.17.2+
