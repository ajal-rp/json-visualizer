# API Specification & Endpoints Reference

## Overview

Complete API specification for the JSON Data Visualizer backend. This document details all endpoints, request/response formats, and implementation requirements.

**Base URL:** `/api/v1`  
**API Version:** 1.0.0  
**Last Updated:** November 23, 2025

---

## Table of Contents

1. [Authentication & User Management](#1-authentication--user-management)
2. [JSON → Schema → DB Models](#2-json--schema--db-models)
3. [Database Tables Management](#3-database-tables-management)
4. [CRUD Simulation Engine](#4-crud-simulation-engine)
5. [Projects (User Workspaces)](#5-projects-user-workspaces)
6. [Animation Timeline](#6-animation-timeline)
7. [Real Database Operations](#7-real-database-operations)
8. [Export/Import](#8-exportimport)
9. [Logs & Analytics](#9-logs--analytics)
10. [Admin & System](#10-admin--system)

---

## 1. Authentication & User Management

### 1.1 POST /auth/register
**Description:** Register a new user account

**Parameters:**
- `email` (string, required) - User email address
- `password` (string, required) - Password (min 8 chars, must contain uppercase, lowercase, number)
- `name` (string, required) - User's full name

**Sample Request:**
```json
{
  "email": "a@a.com",
  "password": "Pass123",
  "name": "Tobi"
}
```

**Sample Response (201 Created):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "a@a.com",
  "name": "Tobi",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "created_at": "2025-11-23T10:30:00Z"
}
```

**Error Responses:**
- `400 Bad Request` - Invalid email format or weak password
- `409 Conflict` - Email already registered

---

### 1.2 POST /auth/login
**Description:** Authenticate user and receive JWT token

**Parameters:**
- `email` (string, required) - User email
- `password` (string, required) - User password

**Sample Request:**
```json
{
  "email": "a@a.com",
  "password": "Pass123"
}
```

**Sample Response (200 OK):**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "a@a.com",
    "name": "Tobi",
    "created_at": "2025-11-23T10:30:00Z"
  }
}
```

**Error Responses:**
- `401 Unauthorized` - Invalid credentials
- `404 Not Found` - User not found

---

### 1.3 GET /auth/me
**Description:** Get currently authenticated user information

**Headers:**
- `Authorization: Bearer <token>` (required)

**Sample Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "a@a.com",
  "name": "Tobi",
  "is_active": true,
  "created_at": "2025-11-23T10:30:00Z",
  "last_login": "2025-11-23T10:45:00Z"
}
```

**Error Responses:**
- `401 Unauthorized` - Missing or invalid token

---

### 1.4 POST /auth/logout
**Description:** Invalidate user token (blacklist)

**Headers:**
- `Authorization: Bearer <token>` (required)

**Sample Response (200 OK):**
```json
{
  "message": "Logged out successfully",
  "timestamp": "2025-11-23T10:50:00Z"
}
```

**Error Responses:**
- `401 Unauthorized` - Invalid token

---

### 1.5 POST /auth/refresh
**Description:** Refresh access token using refresh token

**Parameters:**
- `refresh_token` (string, required) - Valid refresh token

**Sample Request:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Sample Response (200 OK):**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Responses:**
- `401 Unauthorized` - Invalid or expired refresh token

---

## 2. JSON → Schema → DB Models

### 2.1 POST /schema/parse-json
**Description:** Validate and parse JSON, automatically infer database tables and columns

**Parameters:**
- `json` (object, required) - Raw JSON data to parse

**Sample Request:**
```json
{
  "json": {
    "users": [
      {
        "id": 1,
        "name": "John",
        "email": "john@example.com",
        "profile": {
          "age": 28,
          "country": "USA"
        }
      }
    ]
  }
}
```

**Sample Response (200 OK):**
```json
{
  "tables": [
    {
      "tableName": "root",
      "columns": [
        {
          "name": "id",
          "type": "INTEGER",
          "nullable": false,
          "isPrimaryKey": true
        }
      ],
      "primaryKey": "id",
      "relations": []
    },
    {
      "tableName": "root_users",
      "columns": [
        {
          "name": "id",
          "type": "INTEGER",
          "nullable": false,
          "isPrimaryKey": true
        },
        {
          "name": "name",
          "type": "VARCHAR",
          "nullable": true
        },
        {
          "name": "email",
          "type": "VARCHAR",
          "nullable": true
        }
      ],
      "relations": [
        {
          "fromTable": "root",
          "toTable": "root_users",
          "type": "one_to_many"
        }
      ]
    },
    {
      "tableName": "root_users_profile",
      "columns": [
        {
          "name": "age",
          "type": "INTEGER",
          "nullable": true
        },
        {
          "name": "country",
          "type": "VARCHAR",
          "nullable": true
        }
      ],
      "relations": [
        {
          "fromTable": "root_users",
          "toTable": "root_users_profile",
          "type": "one_to_one"
        }
      ]
    }
  ],
  "relationshipCount": 2,
  "columnCount": 7
}
```

**Error Responses:**
- `400 Bad Request` - Invalid JSON format
- `413 Payload Too Large` - JSON exceeds maximum size (10MB)
- `422 Unprocessable Entity` - JSON structure too complex

---

### 2.2 POST /schema/generate-er
**Description:** Generate Entity Relationship Diagram (ERD) from inferred schema

**Parameters:**
- `schema` (object, required) - Inferred schema from parse-json endpoint

**Sample Request:**
```json
{
  "schema": {
    "tables": [...],
    "relations": [...]
  }
}
```

**Sample Response (200 OK):**
```json
{
  "erd": {
    "entities": [
      {
        "id": "users",
        "name": "users",
        "attributes": [
          {
            "name": "id",
            "type": "INTEGER",
            "key": "PK"
          }
        ]
      }
    ],
    "relationships": [
      {
        "from": "users",
        "to": "orders",
        "cardinality": "1:N",
        "type": "one_to_many"
      }
    ],
    "mermaidDiagram": "erDiagram\n  USERS ||--o{ ORDERS : places\n  ..."
  }
}
```

**Error Responses:**
- `400 Bad Request` - Invalid schema format

---

### 2.3 POST /schema/save
**Description:** Save inferred schema to database for user's project

**Parameters:**
- `project_id` (UUID, required) - Project to save schema into
- `schema` (object, required) - Complete schema object with tables and relations

**Sample Request:**
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "schema": {
    "tables": [...],
    "relations": [...]
  }
}
```

**Sample Response (201 Created):**
```json
{
  "id": "11",
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "schema": {...},
  "tables_created": 3,
  "relations_created": 2,
  "created_at": "2025-11-23T10:30:00Z"
}
```

**Error Responses:**
- `401 Unauthorized` - User not authenticated
- `403 Forbidden` - User doesn't own this project
- `404 Not Found` - Project not found
- `409 Conflict` - Schema already exists for this project

---

## 3. Database Tables Management

### 3.1 GET /tables
**Description:** List all tables for user's current project

**Query Parameters:**
- `project_id` (UUID, required) - Project ID

**Sample Response (200 OK):**
```json
[
  {
    "id": "table-1",
    "name": "users",
    "recordCount": 150,
    "columns": [
      {
        "id": "col-1",
        "name": "id",
        "type": "INTEGER",
        "isPrimaryKey": true,
        "isNullable": false
      },
      {
        "id": "col-2",
        "name": "email",
        "type": "VARCHAR",
        "isPrimaryKey": false,
        "isNullable": false
      }
    ],
    "relations": [
      {
        "id": "rel-1",
        "fromTable": "users",
        "toTable": "orders",
        "type": "one_to_many"
      }
    ],
    "created_at": "2025-11-23T10:30:00Z"
  }
]
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated
- `404 Not Found` - Project not found

---

### 3.2 POST /tables/create
**Description:** Create a new table dynamically

**Parameters:**
- `project_id` (UUID, required) - Project ID
- `tableName` (string, required) - Table name
- `columns` (array, required) - Array of column definitions
- `relations` (array, optional) - Array of relationship definitions

**Sample Request:**
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "tableName": "orders",
  "columns": [
    {
      "name": "id",
      "type": "INTEGER",
      "isPrimaryKey": true,
      "isNullable": false
    },
    {
      "name": "user_id",
      "type": "INTEGER",
      "isForeignKey": true,
      "references": "users.id"
    },
    {
      "name": "total",
      "type": "DECIMAL",
      "isNullable": false
    }
  ],
  "relations": [
    {
      "fromTable": "users",
      "fromColumn": "id",
      "toTable": "orders",
      "toColumn": "user_id",
      "type": "one_to_many"
    }
  ]
}
```

**Sample Response (201 Created):**
```json
{
  "message": "Table 'orders' created successfully",
  "table_id": "table-2",
  "column_count": 3,
  "relation_count": 1
}
```

**Error Responses:**
- `400 Bad Request` - Invalid table name or columns
- `409 Conflict` - Table already exists

---

### 3.3 POST /tables/update
**Description:** Alter table schema (add/update/remove columns)

**Parameters:**
- `project_id` (UUID, required)
- `table_id` (UUID, required) - Table to update
- `updates` (array, required) - Array of update operations

**Sample Request:**
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "table_id": "table-2",
  "updates": [
    {
      "operation": "add",
      "column": {
        "name": "status",
        "type": "VARCHAR",
        "isNullable": true
      }
    },
    {
      "operation": "modify",
      "column_id": "col-3",
      "changes": {
        "isNullable": false
      }
    }
  ]
}
```

**Sample Response (200 OK):**
```json
{
  "message": "Table updated successfully",
  "changes_applied": 2,
  "columns_now": 4
}
```

**Error Responses:**
- `404 Not Found` - Table not found
- `400 Bad Request` - Invalid update operation

---

### 3.4 DELETE /tables/:id
**Description:** Drop table from project

**Path Parameters:**
- `id` (UUID) - Table ID

**Query Parameters:**
- `project_id` (UUID, required)

**Sample Response (200 OK):**
```json
{
  "message": "Table deleted successfully",
  "table_id": "table-2",
  "related_relations_removed": 2
}
```

**Error Responses:**
- `404 Not Found` - Table not found
- `409 Conflict` - Table has dependent data

---

## 4. CRUD Simulation Engine

### 4.1 POST /simulate/select
**Description:** Simulate SELECT query with optional JOINs and WHERE clauses

**Parameters:**
- `table` (string, required) - Table name to select from
- `filters` (object, optional) - WHERE clause conditions
- `joins` (array, optional) - JOIN specifications
- `columns` (array, optional) - Specific columns to select

**Sample Request:**
```json
{
  "table": "users",
  "filters": {
    "age": {"$gte": 18},
    "country": "USA"
  },
  "joins": [
    {
      "table": "orders",
      "on": "users.id = orders.user_id",
      "type": "left"
    }
  ],
  "columns": ["users.id", "users.name", "orders.total"]
}
```

**Sample Response (200 OK):**
```json
{
  "steps": [
    {
      "step": 1,
      "action": "scan_table",
      "table": "users",
      "description": "Full table scan of users"
    },
    {
      "step": 2,
      "action": "filter",
      "condition": "age >= 18 AND country = 'USA'",
      "rows_matched": 45
    },
    {
      "step": 3,
      "action": "join",
      "with_table": "orders",
      "condition": "users.id = orders.user_id",
      "result_rows": 120
    },
    {
      "step": 4,
      "action": "project",
      "columns": ["id", "name", "total"],
      "result_rows": 120
    }
  ],
  "result": [
    {
      "id": 1,
      "name": "John",
      "total": 250.75
    },
    {
      "id": 2,
      "name": "Jane",
      "total": 150.00
    }
  ],
  "execution_time_ms": 42
}
```

**Error Responses:**
- `400 Bad Request` - Invalid table or filter syntax
- `404 Not Found` - Table not found

---

### 4.2 POST /simulate/insert
**Description:** Simulate INSERT operation with animation steps

**Parameters:**
- `table` (string, required) - Table name
- `payload` (object, required) - Data to insert

**Sample Request:**
```json
{
  "table": "users",
  "payload": {
    "name": "Alice",
    "email": "alice@example.com",
    "age": 25
  }
}
```

**Sample Response (200 OK):**
```json
{
  "steps": [
    {
      "step": 1,
      "action": "validate_input",
      "description": "Validating input data against schema"
    },
    {
      "step": 2,
      "action": "check_constraints",
      "description": "Checking unique and NOT NULL constraints"
    },
    {
      "step": 3,
      "action": "allocate_storage",
      "description": "Allocating storage for new row"
    },
    {
      "step": 4,
      "action": "insert_row",
      "description": "Inserting row into table",
      "row_id": 151
    },
    {
      "step": 5,
      "action": "update_indexes",
      "description": "Updating table indexes"
    },
    {
      "step": 6,
      "action": "commit",
      "description": "Committing transaction"
    }
  ],
  "inserted_id": 151,
  "rows_affected": 1,
  "execution_time_ms": 12
}
```

**Error Responses:**
- `400 Bad Request` - Invalid data or schema mismatch
- `409 Conflict` - Constraint violation

---

### 4.3 POST /simulate/update
**Description:** Simulate UPDATE operation with animation steps

**Parameters:**
- `table` (string, required) - Table name
- `conditions` (object, required) - WHERE clause
- `payload` (object, required) - New values

**Sample Request:**
```json
{
  "table": "users",
  "conditions": {
    "id": 5
  },
  "payload": {
    "name": "Robert",
    "age": 30
  }
}
```

**Sample Response (200 OK):**
```json
{
  "steps": [
    {
      "step": 1,
      "action": "find_rows",
      "description": "Finding rows matching WHERE condition",
      "rows_found": 1
    },
    {
      "step": 2,
      "action": "validate_changes",
      "description": "Validating new values"
    },
    {
      "step": 3,
      "action": "update_rows",
      "description": "Updating rows",
      "fields_changed": 2
    },
    {
      "step": 4,
      "action": "commit",
      "description": "Committing transaction"
    }
  ],
  "updated": 1,
  "execution_time_ms": 8
}
```

**Error Responses:**
- `400 Bad Request` - Invalid conditions or data
- `404 Not Found` - No rows match conditions

---

### 4.4 POST /simulate/delete
**Description:** Simulate DELETE operation with animation steps

**Parameters:**
- `table` (string, required) - Table name
- `conditions` (object, required) - WHERE clause

**Sample Request:**
```json
{
  "table": "users",
  "conditions": {
    "id": 5
  }
}
```

**Sample Response (200 OK):**
```json
{
  "steps": [
    {
      "step": 1,
      "action": "find_rows",
      "description": "Finding rows matching WHERE condition",
      "rows_found": 1
    },
    {
      "step": 2,
      "action": "check_foreign_keys",
      "description": "Checking for foreign key references",
      "safe_to_delete": true
    },
    {
      "step": 3,
      "action": "delete_rows",
      "description": "Marking rows for deletion"
    },
    {
      "step": 4,
      "action": "cleanup_indexes",
      "description": "Updating indexes"
    },
    {
      "step": 5,
      "action": "commit",
      "description": "Committing transaction"
    }
  ],
  "deleted": 1,
  "execution_time_ms": 10
}
```

**Error Responses:**
- `400 Bad Request` - Invalid conditions
- `409 Conflict` - Foreign key constraint violation

---

## 5. Projects (User Workspaces)

### 5.1 POST /projects/create
**Description:** Create a new project workspace

**Parameters:**
- `name` (string, required) - Project name
- `description` (string, optional) - Project description

**Sample Request:**
```json
{
  "name": "E-Commerce DB",
  "description": "Database schema for online store"
}
```

**Sample Response (201 Created):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "E-Commerce DB",
  "description": "Database schema for online store",
  "user_id": "550e8400-e29b-41d4-a716-446655440001",
  "tables_count": 0,
  "created_at": "2025-11-23T10:30:00Z"
}
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated
- `400 Bad Request` - Missing required fields

---

### 5.2 GET /projects
**Description:** List all projects for authenticated user

**Query Parameters:**
- `limit` (integer, optional, default=20) - Results per page
- `offset` (integer, optional, default=0) - Pagination offset

**Sample Response (200 OK):**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "E-Commerce DB",
    "description": "Database schema for online store",
    "tables_count": 5,
    "created_at": "2025-11-23T10:30:00Z",
    "updated_at": "2025-11-23T14:00:00Z"
  },
  {
    "id": "550e8400-e29b-41d4-a716-446655440002",
    "name": "CRM System",
    "description": "Customer relationship management",
    "tables_count": 8,
    "created_at": "2025-11-20T09:15:00Z",
    "updated_at": "2025-11-22T16:45:00Z"
  }
]
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated

---

### 5.3 GET /projects/:id
**Description:** Get complete project details including schema and tables

**Path Parameters:**
- `id` (UUID) - Project ID

**Sample Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "name": "E-Commerce DB",
  "description": "Database schema for online store",
  "schema": {
    "tables": [
      {
        "id": "table-1",
        "name": "users",
        "columns": [...],
        "relations": [...]
      }
    ]
  },
  "tables": [
    {
      "id": "table-1",
      "name": "users",
      "record_count": 150,
      "columns": [...]
    }
  ],
  "simulation_logs": [
    {
      "id": "log-1",
      "operation": "insert",
      "executed_at": "2025-11-23T10:30:00Z"
    }
  ],
  "created_at": "2025-11-23T10:30:00Z",
  "updated_at": "2025-11-23T14:00:00Z"
}
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated
- `403 Forbidden` - User doesn't own this project
- `404 Not Found` - Project not found

---

### 5.4 DELETE /projects/:id
**Description:** Delete user project and all associated data

**Path Parameters:**
- `id` (UUID) - Project ID

**Sample Response (200 OK):**
```json
{
  "message": "Project deleted successfully",
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "deleted_tables": 5,
  "deleted_records": 0
}
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated
- `403 Forbidden` - User doesn't own this project
- `404 Not Found` - Project not found

---

## 6. Animation Timeline

### 6.1 GET /animation/steps/:id
**Description:** Fetch previous simulation steps for replay/visualization

**Path Parameters:**
- `id` (UUID) - Simulation ID

**Sample Response (200 OK):**
```json
{
  "simulation_id": "sim-123",
  "operation_type": "insert",
  "table": "users",
  "steps": [
    {
      "step": 1,
      "action": "validate_input",
      "duration_ms": 5
    },
    {
      "step": 2,
      "action": "check_constraints",
      "duration_ms": 3
    },
    {
      "step": 3,
      "action": "insert_row",
      "duration_ms": 8,
      "row_id": 151
    }
  ],
  "total_duration_ms": 16,
  "created_at": "2025-11-23T10:30:00Z"
}
```

**Error Responses:**
- `404 Not Found` - Simulation not found

---

### 6.2 POST /animation/save
**Description:** Store animation/simulation for user reference and replay

**Parameters:**
- `project_id` (UUID, required)
- `steps` (array, required) - Animation step objects
- `operation_type` (string, required) - Type of operation (insert, update, delete, select)
- `table` (string, required) - Target table
- `description` (string, optional) - User description

**Sample Request:**
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "steps": [
    {
      "step": 1,
      "action": "validate_input",
      "description": "Validating input data"
    },
    {
      "step": 2,
      "action": "insert_row",
      "description": "Inserting row"
    }
  ],
  "operation_type": "insert",
  "table": "users",
  "description": "Adding new user Alice"
}
```

**Sample Response (201 Created):**
```json
{
  "id": "44",
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "operation_type": "insert",
  "table": "users",
  "step_count": 2,
  "created_at": "2025-11-23T10:30:00Z"
}
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated
- `400 Bad Request` - Invalid steps format

---

## 7. Real Database Operations

### 7.1 POST /data/:table
**Description:** Insert real record into project database

**Path Parameters:**
- `table` (string) - Table name

**Query Parameters:**
- `project_id` (UUID, required) - Project ID

**Sample Request:**
```json
{
  "name": "Alice",
  "email": "alice@example.com",
  "age": 25
}
```

**Sample Response (201 Created):**
```json
{
  "id": 1,
  "name": "Alice",
  "email": "alice@example.com",
  "age": 25,
  "created_at": "2025-11-23T10:30:00Z"
}
```

**Error Responses:**
- `400 Bad Request` - Schema validation failed
- `404 Not Found` - Table not found
- `409 Conflict` - Constraint violation

---

### 7.2 GET /data/:table
**Description:** Query real data from project database

**Path Parameters:**
- `table` (string) - Table name

**Query Parameters:**
- `project_id` (UUID, required)
- `limit` (integer, default=100)
- `offset` (integer, default=0)
- `filter` (string, optional) - JSON filter conditions
- `sort` (string, optional) - Sort specification

**Sample Response (200 OK):**
```json
[
  {
    "id": 1,
    "name": "Alice",
    "email": "alice@example.com",
    "age": 25,
    "created_at": "2025-11-23T10:30:00Z"
  },
  {
    "id": 2,
    "name": "Bob",
    "email": "bob@example.com",
    "age": 30,
    "created_at": "2025-11-23T10:35:00Z"
  }
]
```

**Error Responses:**
- `404 Not Found` - Table not found

---

### 7.3 PUT /data/:table/:id
**Description:** Update record in project database

**Path Parameters:**
- `table` (string) - Table name
- `id` (integer/UUID) - Record ID

**Query Parameters:**
- `project_id` (UUID, required)

**Sample Request:**
```json
{
  "name": "Alicia",
  "age": 26
}
```

**Sample Response (200 OK):**
```json
{
  "updated": 1,
  "record": {
    "id": 1,
    "name": "Alicia",
    "email": "alice@example.com",
    "age": 26
  }
}
```

**Error Responses:**
- `404 Not Found` - Record or table not found
- `400 Bad Request` - Schema validation failed

---

### 7.4 DELETE /data/:table/:id
**Description:** Delete record from project database

**Path Parameters:**
- `table` (string) - Table name
- `id` (integer/UUID) - Record ID

**Query Parameters:**
- `project_id` (UUID, required)

**Sample Response (200 OK):**
```json
{
  "deleted": 1,
  "record_id": 1
}
```

**Error Responses:**
- `404 Not Found` - Record or table not found
- `409 Conflict` - Foreign key constraint violation

---

## 8. Export/Import

### 8.1 GET /export/schema/:projectId
**Description:** Export database schema as JSON

**Path Parameters:**
- `projectId` (UUID) - Project ID

**Sample Response (200 OK):**
```json
{
  "schema": {
    "version": "1.0",
    "project": {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "name": "E-Commerce DB",
      "created_at": "2025-11-23T10:30:00Z"
    },
    "tables": [
      {
        "name": "users",
        "columns": [
          {
            "name": "id",
            "type": "INTEGER",
            "constraints": ["PRIMARY KEY"]
          }
        ]
      }
    ],
    "relations": [...]
  }
}
```

**Error Responses:**
- `404 Not Found` - Project not found
- `403 Forbidden` - Access denied

---

### 8.2 GET /export/erd/:projectId
**Description:** Export ER diagram as SVG

**Path Parameters:**
- `projectId` (UUID) - Project ID

**Sample Response (200 OK):**
```
Content-Type: image/svg+xml

<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600">
  <!-- ERD diagram SVG -->
</svg>
```

**Error Responses:**
- `404 Not Found` - Project not found

---

### 8.3 POST /import/schema
**Description:** Import schema into existing or new project

**Parameters:**
- `schema` (object, required) - Schema JSON to import
- `project_id` (UUID, optional) - Existing project or create new

**Sample Request:**
```json
{
  "schema": {
    "tables": [...],
    "relations": [...]
  }
}
```

**Sample Response (201 Created):**
```json
{
  "message": "Schema imported successfully",
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "tables_created": 5,
  "relations_created": 3
}
```

**Error Responses:**
- `400 Bad Request` - Invalid schema format
- `409 Conflict` - Tables already exist

---

## 9. Logs & Analytics

### 9.1 GET /logs/:projectId
**Description:** Retrieve all CRUD simulation logs for project

**Path Parameters:**
- `projectId` (UUID) - Project ID

**Query Parameters:**
- `limit` (integer, default=50)
- `offset` (integer, default=0)
- `operation_type` (string, optional) - Filter by operation

**Sample Response (200 OK):**
```json
[
  {
    "id": "log-1",
    "operation": "insert",
    "table": "users",
    "user_id": "550e8400-e29b-41d4-a716-446655440001",
    "timestamp": "2025-11-23T10:30:00Z",
    "duration_ms": 12,
    "affected_rows": 1,
    "status": "success"
  },
  {
    "id": "log-2",
    "operation": "update",
    "table": "users",
    "user_id": "550e8400-e29b-41d4-a716-446655440001",
    "timestamp": "2025-11-23T10:35:00Z",
    "duration_ms": 8,
    "affected_rows": 1,
    "status": "success"
  }
]
```

**Error Responses:**
- `404 Not Found` - Project not found
- `403 Forbidden` - Access denied

---

### 9.2 POST /logs/save
**Description:** Save simulation or real operation log

**Parameters:**
- `project_id` (UUID, required)
- `event` (string, required) - Operation type
- `table` (string, required) - Table name
- `details` (object, optional) - Additional details
- `status` (string, required) - success or failed
- `duration_ms` (integer, required) - Execution time

**Sample Request:**
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "event": "insert",
  "table": "users",
  "details": {
    "row_id": 151,
    "values": {"name": "Alice"}
  },
  "status": "success",
  "duration_ms": 12
}
```

**Sample Response (201 Created):**
```json
{
  "id": "9",
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "event": "insert",
  "created_at": "2025-11-23T10:30:00Z"
}
```

**Error Responses:**
- `400 Bad Request` - Invalid event format

---

## 10. Admin & System

### 10.1 GET /admin/projects
**Description:** Admin endpoint to view all projects across system

**Headers:**
- `Authorization: Bearer <admin_token>` (required)

**Query Parameters:**
- `limit` (integer, default=100)
- `offset` (integer, default=0)

**Sample Response (200 OK):**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "name": "E-Commerce DB",
    "user_id": "550e8400-e29b-41d4-a716-446655440001",
    "user_email": "user@example.com",
    "tables_count": 5,
    "created_at": "2025-11-23T10:30:00Z"
  }
]
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated or invalid token
- `403 Forbidden` - User doesn't have admin privileges

---

### 10.2 GET /admin/users
**Description:** Admin endpoint to view all users in system

**Headers:**
- `Authorization: Bearer <admin_token>` (required)

**Query Parameters:**
- `limit` (integer, default=100)
- `offset` (integer, default=0)
- `status` (string, optional) - Filter by active/inactive

**Sample Response (200 OK):**
```json
[
  {
    "id": "550e8400-e29b-41d4-a716-446655440001",
    "email": "user@example.com",
    "name": "Tobi",
    "is_active": true,
    "projects_count": 3,
    "created_at": "2025-11-23T10:30:00Z",
    "last_login": "2025-11-23T14:00:00Z"
  }
]
```

**Error Responses:**
- `401 Unauthorized` - Not authenticated or invalid token
- `403 Forbidden` - User doesn't have admin privileges

---

## Error Response Format

All error responses follow this standard format:

```json
{
  "error": "error_code",
  "message": "Human readable error message",
  "details": {
    "field": "additional error details"
  },
  "timestamp": "2025-11-23T10:30:00Z",
  "request_id": "550e8400-e29b-41d4-a716-446655440000"
}
```

## Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK - Success |
| 201 | Created - Resource created |
| 400 | Bad Request - Invalid input |
| 401 | Unauthorized - Authentication required |
| 403 | Forbidden - Permission denied |
| 404 | Not Found - Resource not found |
| 409 | Conflict - Resource conflict |
| 413 | Payload Too Large - Request body too large |
| 422 | Unprocessable Entity - Validation failed |
| 500 | Internal Server Error - Server error |

---

**Last Updated:** November 23, 2025  
**Version:** 1.0.0  
**Status:** Ready for Implementation
