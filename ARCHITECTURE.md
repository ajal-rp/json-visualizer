# JSON Data Visualizer - FastAPI Backend
## Complete Technical Documentation

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Database Schema](#database-schema)
4. [API Endpoints](#api-endpoints)
5. [Business Logic](#business-logic)
6. [Data Flow](#data-flow)
7. [Configuration](#configuration)
8. [Deployment](#deployment)
9. [Known Issues & Roadmap](#known-issues--roadmap)

---

## Project Overview

**Project Name:** Data Visualizer  
**Technology Stack:** FastAPI, PostgreSQL, SQLAlchemy, Alembic  
**Python Version:** ≥3.11  
**Purpose:** Real-time JSON-to-database schema inference and visualization

### Key Features (Current & Planned)
- ✅ Automatic schema inference from arbitrary JSON data
- ✅ PostgreSQL-backed data persistence
- ✅ Relationship detection (one-to-one, one-to-many)
- ⏳ REST API for CRUD operations
- ⏳ SQL code generation and execution
- ⏳ Animation logs for visualization
- ⏳ User authentication and authorization
- ⏳ Rate limiting and monitoring

---

## Architecture

### High-Level System Architecture

```mermaid
graph TB
    Client["🌐 Frontend Client<br/>(React/Vue)"]
    
    subgraph "FastAPI Backend"
        direction TB
        Router["📡 API Router<br/>(inference.py)"]
        Middleware["🔐 Middleware<br/>CORS, Auth, Logging"]
        Service["⚙️ SchemaInferenceService<br/>(Business Logic)"]
        DB["💾 SQLAlchemy ORM<br/>(Database Layer)"]
    end
    
    subgraph "PostgreSQL Database"
        direction TB
        Users["👤 Users Table"]
        Projects["📁 Projects Table"]
        JSONInputs["📄 JSON Inputs"]
        InferredTables["📊 Inferred Tables"]
        TableColumns["🏷️ Table Columns"]
        Relationships["🔗 Relationships"]
        GeneratedSQL["💬 Generated SQL"]
        SimulationLogs["📹 Simulation Logs"]
    end
    
    Redis["⚡ Redis Cache<br/>(Session/Queue)"]
    
    Client -->|HTTP Requests| Router
    Router --> Middleware
    Middleware --> Service
    Service --> DB
    DB --> Users
    DB --> Projects
    DB --> JSONInputs
    DB --> InferredTables
    DB --> TableColumns
    DB --> Relationships
    DB --> GeneratedSQL
    DB --> SimulationLogs
    Router -->|Cache Operations| Redis
    Service -->|Background Jobs| Redis
    
    style Client fill:#e1f5ff
    style Router fill:#fff3e0
    style Middleware fill:#f3e5f5
    style Service fill:#e8f5e9
    style DB fill:#fce4ec
    style Redis fill:#fff9c4
```

### Project Directory Structure

```mermaid
graph LR
    Root["📦 data_visualizer"]
    
    Root --> Backend["📂 backend"]
    Backend --> App["📂 app"]
    Backend --> Alembic["📂 alembic"]
    Backend --> Config["⚙️ pyproject.toml<br/>alembic.ini"]
    
    App --> API["📂 api<br/>inference.py"]
    App --> Models["📂 models<br/>User, Project, etc"]
    App --> Schemas["📂 schemas<br/>schema_inference.py"]
    App --> Services["📂 services<br/>(Empty)"]
    App --> Utils["📂 utils<br/>(Empty)"]
    App --> Core["📂 core<br/>config, database"]
    App --> Main["📄 main.py"]
    
    Alembic --> Versions["📂 versions<br/>Migrations"]
    Alembic --> EnvPy["📄 env.py<br/>script.py.mako"]
    
    Root --> Frontend["📂 frontend<br/>(Not documented)"]
    
    style App fill:#e3f2fd
    style Models fill:#e8f5e9
    style API fill:#fff3e0
    style Core fill:#f3e5f5
```

---

## Database Schema

### Entity Relationship Diagram (ERD)

```mermaid
erDiagram
    USERS ||--o{ PROJECTS : owns
    USERS {
        uuid id PK
        string email UK
        string password_hash
        datetime created_at
    }
    
    PROJECTS ||--o{ JSON_INPUTS : contains
    PROJECTS ||--o{ INFERRED_TABLES : produces
    PROJECTS ||--o{ TABLE_RELATIONSHIPS : defines
    PROJECTS ||--o{ GENERATED_SQL : generates
    PROJECTS ||--o{ SIMULATION_LOGS : logs
    PROJECTS {
        uuid id PK
        string name
        string description
        datetime created_at
        datetime updated_at
    }
    
    JSON_INPUTS {
        uuid id PK
        uuid project_id FK
        jsonb raw_json
        datetime created_at
        datetime updated_at
    }
    
    INFERRED_TABLES ||--o{ TABLE_COLUMNS : contains
    INFERRED_TABLES ||--o{ TABLE_RELATIONSHIPS : participates
    INFERRED_TABLES {
        uuid id PK
        string project_id FK
        boolean is_join_table
        datetime created_at
        datetime updated_at
    }
    
    TABLE_COLUMNS {
        uuid id PK
        uuid project_id FK
        string column_name
        string data_type
        boolean is_primary_key
        boolean is_foreign_key
        string references_table
        string references_column
        boolean nullable
        datetime created_at
        datetime updated_at
    }
    
    TABLE_RELATIONSHIPS {
        uuid id PK
        uuid project_id FK
        uuid from_table_id FK
        uuid to_table_id FK
        string relationship_type
        datetime created_at
        datetime updated_at
    }
    
    GENERATED_SQL {
        uuid id PK
        uuid project_id FK
        text sql_text
        string type
    }
    
    SIMULATION_LOGS {
        uuid id PK
        uuid project_id FK
        string operation_type
        jsonb animation_steps
        datetime created_at
        datetime updated_at
    }
```

### Detailed Table Specifications

#### 1. **USERS** Table
```
Purpose: Store user account information
Schema:
├── id (UUID, PK)              - Unique user identifier
├── email (VARCHAR, UNIQUE)    - User email for login
├── password_hash (VARCHAR)    - Hashed password using bcrypt
├── created_at (TIMESTAMP)     - Account creation time
└── is_active (BOOLEAN)        - Account status [MISSING - TO ADD]
```

#### 2. **PROJECTS** Table
```
Purpose: Organize user work into projects
Schema:
├── id (UUID, PK)              - Unique project identifier
├── name (VARCHAR)             - Project name
├── description (VARCHAR)      - Project description
├── created_at (TIMESTAMP)     - Project creation time
└── updated_at (TIMESTAMP)     - Last modification time
```

#### 3. **JSON_INPUTS** Table
```
Purpose: Store raw JSON data uploads
Schema:
├── id (UUID, PK)              - Unique input identifier
├── project_id (UUID, FK)      - Associated project
├── raw_json (JSONB)           - Raw JSON document
├── created_at (TIMESTAMP)     - Upload time
└── updated_at (TIMESTAMP)     - Last update time
```

#### 4. **INFERRED_TABLES** Table
```
Purpose: Store inferred database tables from JSON schema
Schema:
├── id (UUID, PK)              - Unique table identifier
├── project_id (VARCHAR, FK)   - Associated project [BUG: Should be UUID FK]
├── is_join_table (BOOLEAN)    - Is this a junction table?
├── created_at (TIMESTAMP)     - Creation time
└── updated_at (TIMESTAMP)     - Last update time
```

#### 5. **TABLE_COLUMNS** Table
```
Purpose: Store column definitions for inferred tables
Schema:
├── id (UUID, PK)              - Unique column identifier
├── project_id (UUID, FK)      - Associated project [BUG: Should be table_id FK to INFERRED_TABLES]
├── column_name (VARCHAR)      - Column name
├── data_type (VARCHAR)        - SQL data type (VARCHAR, INTEGER, etc)
├── is_primary_key (BOOLEAN)   - Primary key flag [BUG: Default should be FALSE]
├── is_foreign_key (BOOLEAN)   - Foreign key flag [BUG: Default should be FALSE]
├── references_table (VARCHAR) - Target table for FK
├── references_column (VARCHAR)- Target column for FK
├── nullable (BOOLEAN)         - Allow NULL values
├── created_at (TIMESTAMP)     - Creation time
└── updated_at (TIMESTAMP)     - Last update time
```

#### 6. **TABLE_RELATIONSHIPS** Table
```
Purpose: Store relationships between inferred tables
Schema:
├── id (UUID, PK)              - Unique relationship identifier
├── project_id (UUID, FK)      - Associated project
├── from_table_id (UUID, FK)   - Source table
├── to_table_id (UUID, FK)     - Target table
├── relationship_type (VARCHAR)- Type: one_to_one, one_to_many, many_to_many
├── created_at (TIMESTAMP)     - Creation time
└── updated_at (TIMESTAMP)     - Last update time
```

#### 7. **GENERATED_SQL** Table
```
Purpose: Store generated SQL statements
Schema:
├── id (UUID, PK)              - Unique SQL identifier
├── project_id (UUID, FK)      - Associated project
├── sql_text (TEXT)            - SQL query
└── type (VARCHAR)             - Type: CREATE, INSERT, UPDATE, SELECT, DELETE
```

#### 8. **SIMULATION_LOGS** Table
```
Purpose: Store animation/visualization logs
Schema:
├── id (UUID, PK)              - Unique log identifier
├── project_id (UUID, FK)      - Associated project
├── operation_type (VARCHAR)   - Operation: create_table, add_column, etc
├── animation_steps (JSONB)    - Animation frame data
├── created_at (TIMESTAMP)     - Creation time
└── updated_at (TIMESTAMP)     - Last update time
```

---

## API Endpoints

### Current Endpoints

```mermaid
graph LR
    Client["📱 Client"]
    
    subgraph "Inference Service"
        E1["POST /schema/infer<br/>(With JSON Body)"]
        E2["POST /schema/infer/{id}<br/>(From DB Record)"]
        Health["GET /<br/>(Health Check)"]
    end
    
    Client -->|JSON Payload| E1
    Client -->|UUID| E2
    Client -->|Status Check| Health
    
    E1 -->|Returns| R1["200 OK<br/>Schema Result"]
    E2 -->|Returns| R2["200 OK<br/>Schema Result<br/>or 404 Error"]
    Health -->|Returns| R3["200 OK<br/>Running"]
    
    style E1 fill:#c8e6c9
    style E2 fill:#c8e6c9
    style Health fill:#fff9c4
```

### Endpoint Details

#### 1. POST /api/infer/v1/schema/infer
**Purpose:** Infer schema from JSON data in request body

**Request:**
```json
{
  "project_id": "550e8400-e29b-41d4-a716-446655440000",
  "raw_json": {
    "data": [
      {
        "id": 1,
        "name": "John Doe",
        "profile": {
          "age": 28,
          "country": "USA"
        }
      }
    ]
  }
}
```

**Response (200 OK):**
```json
{
  "status": "success",
  "schema": {
    "tables": ["root", "root_data", "root_data_profile"],
    "relationships": [
      ["root", "root_data", "one_to_many"],
      ["root_data", "root_data_profile", "one_to_one"]
    ]
  }
}
```

**Error Responses:**
- `400 Bad Request` - Missing project_id or invalid UUID format
- `500 Internal Server Error` - Schema inference failure

---

#### 2. POST /api/infer/v1/schema/infer/{json_input_id}
**Purpose:** Infer schema from existing JSON input record

**Request:**
```
POST /api/infer/v1/schema/infer/550e8400-e29b-41d4-a716-446655440000
```

**Response (200 OK):**
```json
{
  "status": "success",
  "schema": {
    "tables": ["root", "root_data"],
    "relationships": []
  }
}
```

**Error Responses:**
- `400 Bad Request` - Invalid UUID format
- `404 Not Found` - JSONInput record not found
- `500 Internal Server Error` - Processing error

---

#### 3. GET /
**Purpose:** Health check endpoint

**Response (200 OK):**
```json
{
  "status": "running",
  "timestamp": "2025-11-23T10:30:00Z"
}
```

---

### Planned Endpoints (Roadmap)

```mermaid
graph TB
    subgraph "Auth"
        Auth1["POST /auth/register"]
        Auth2["POST /auth/login"]
        Auth3["POST /auth/refresh"]
        Auth4["POST /auth/logout"]
    end
    
    subgraph "Users"
        User1["GET /users/me"]
        User2["PUT /users/me"]
        User3["DELETE /users/me"]
    end
    
    subgraph "Projects"
        Proj1["GET /projects"]
        Proj2["POST /projects"]
        Proj3["GET /projects/{id}"]
        Proj4["PUT /projects/{id}"]
        Proj5["DELETE /projects/{id}"]
    end
    
    subgraph "Schema"
        Schema1["GET /projects/{id}/tables"]
        Schema2["GET /projects/{id}/columns"]
        Schema3["GET /projects/{id}/relationships"]
    end
    
    subgraph "SQL"
        SQL1["GET /projects/{id}/sql"]
        SQL2["POST /projects/{id}/sql/execute"]
    end
    
    style Auth1 fill:#ffcccc
    style Auth2 fill:#ffcccc
    style Auth3 fill:#ffcccc
    style Auth4 fill:#ffcccc
    style User1 fill:#ffe0cc
    style User2 fill:#ffe0cc
    style User3 fill:#ffe0cc
    style Proj1 fill:#fff0cc
    style Proj2 fill:#fff0cc
    style Proj3 fill:#fff0cc
    style Proj4 fill:#fff0cc
    style Proj5 fill:#fff0cc
    style Schema1 fill:#e0f0ff
    style Schema2 fill:#e0f0ff
    style Schema3 fill:#e0f0ff
    style SQL1 fill:#f0e0ff
    style SQL2 fill:#f0e0ff
```

---

## Business Logic

### Schema Inference Engine

```mermaid
flowchart TD
    A["Start: Receive JSON"] --> B["Identify Root Element"]
    B --> C["Process Object"]
    C --> D{Type Check}
    
    D -->|Primitive| E["Map to SQL Type<br/>str→VARCHAR<br/>int→INTEGER<br/>float→FLOAT<br/>bool→BOOLEAN"]
    E --> F["Add Column to Table"]
    
    D -->|Object| G["Create Child Table<br/>Establish one-to-one<br/>Relationship"]
    
    D -->|Array of Objects| H["Create Child Table<br/>Establish one-to-many<br/>Relationship"]
    
    D -->|Array of Primitives| I["Store in VARCHAR<br/>or ARRAY type"]
    
    F --> J{More Items?}
    G --> J
    H --> J
    I --> J
    
    J -->|Yes| D
    J -->|No| K["Persist to Database"]
    
    K --> L["Create InferredTable<br/>Records"]
    L --> M["Create TableColumn<br/>Records"]
    M --> N["Create Relationship<br/>Records"]
    N --> O["Return Schema<br/>Summary"]
    
    style A fill:#e1f5fe
    style O fill:#c8e6c9
    style K fill:#fff9c4
```

### Type Mapping Logic

```mermaid
graph TD
    Input["Python Value"] --> TypeCheck{Get Type}
    
    TypeCheck -->|str| Map1["→ VARCHAR"]
    TypeCheck -->|int| Map2["→ INTEGER"]
    TypeCheck -->|float| Map3["→ FLOAT"]
    TypeCheck -->|bool| Map4["→ BOOLEAN"]
    TypeCheck -->|list| Map5["→ ARRAY or<br/>one_to_many"]
    TypeCheck -->|dict| Map6["→ one_to_one<br/>Relationship"]
    TypeCheck -->|other| Map7["→ TEXT<br/>Default"]
    
    Map1 --> Output["SQL Type"]
    Map2 --> Output
    Map3 --> Output
    Map4 --> Output
    Map5 --> Output
    Map6 --> Output
    Map7 --> Output
    
    style TypeCheck fill:#fff3e0
    style Output fill:#c8e6c9
```

### Database Persistence Flow

```mermaid
sequenceDiagram
    participant API as API Handler
    participant Service as SchemaInferenceService
    participant SQLAlchemy as SQLAlchemy ORM
    participant DB as PostgreSQL
    
    API->>Service: infer(json_data)
    Service->>Service: _process_object(root)
    Service->>Service: _process_array(arrays)
    Service->>Service: _map_type(types)
    Service->>Service: _save()
    
    Service->>SQLAlchemy: Add InferredTable
    SQLAlchemy->>DB: INSERT INTO inferred_tables
    DB-->>SQLAlchemy: Confirm + Return ID
    
    Service->>SQLAlchemy: Add TableColumn
    SQLAlchemy->>DB: INSERT INTO table_columns
    DB-->>SQLAlchemy: Confirm
    
    Service->>SQLAlchemy: Add Relationship
    SQLAlchemy->>DB: INSERT INTO table_relationships
    DB-->>SQLAlchemy: Confirm
    
    Service->>SQLAlchemy: Commit Transaction
    SQLAlchemy->>DB: COMMIT
    
    Service-->>API: Return schema summary
    API-->>Client: HTTP 200 + Results
```

---

## Data Flow

### Complete Request Processing Flow

```mermaid
graph TB
    subgraph "Client Layer"
        REQ["HTTP POST Request<br/>/schema/infer"]
    end
    
    subgraph "FastAPI Layer"
        ROUTER["API Router<br/>@router.post"]
        VALIDATE["Pydantic Validation<br/>SchemaInferenceRequest"]
        AUTH["Authentication Check<br/>[PLANNED]"]
        RATIMIT["Rate Limiting<br/>[PLANNED]"]
    end
    
    subgraph "Business Logic"
        SERVICE["SchemaInferenceService<br/>Instantiation"]
        INFER["infer() Method"]
        PROCESS["_process_object()"]
        ARRAY["_process_array()"]
        MAPTYPE["_map_type()"]
    end
    
    subgraph "Persistence Layer"
        SAVE["_save() Method"]
        DBOP1["Create InferredTable"]
        DBOP2["Create TableColumn"]
        DBOP3["Create Relationship"]
        DBOP4["Commit Transaction"]
    end
    
    subgraph "Response Layer"
        RESPONSE["Build Response<br/>status + schema"]
        HTTP["HTTP 200<br/>+ JSON Body"]
    end
    
    subgraph "Data Storage"
        DB1["inferred_tables"]
        DB2["table_columns"]
        DB3["table_relationships"]
    end
    
    REQ --> ROUTER
    ROUTER --> VALIDATE
    VALIDATE --> AUTH
    AUTH --> RATIMIT
    
    RATIMIT --> SERVICE
    SERVICE --> INFER
    INFER --> PROCESS
    PROCESS --> ARRAY
    PROCESS --> MAPTYPE
    ARRAY --> MAPTYPE
    
    MAPTYPE --> SAVE
    SAVE --> DBOP1
    DBOP1 --> DBOP2
    DBOP2 --> DBOP3
    DBOP3 --> DBOP4
    
    DBOP1 --> DB1
    DBOP2 --> DB2
    DBOP3 --> DB3
    
    DBOP4 --> RESPONSE
    RESPONSE --> HTTP
    
    style REQ fill:#e1f5fe
    style HTTP fill:#c8e6c9
    style SERVICE fill:#fff3e0
    style SAVE fill:#fff9c4
```

### JSON to Schema Transformation Example

```mermaid
graph LR
    subgraph "Input JSON"
        JSON["<br/>{<br/>  data: [<br/>    {<br/>      id: 1,<br/>      name: John,<br/>      profile: {age: 28}<br/>    }<br/>  ]<br/>}"]
    end
    
    subgraph "Processing Steps"
        STEP1["1. Identify root<br/>table: root"]
        STEP2["2. Process array<br/>Create: root_data"]
        STEP3["3. Process nested obj<br/>Create: root_data_profile"]
        STEP4["4. Extract primitives<br/>Create columns"]
    end
    
    subgraph "Output Schema"
        TABLES["📊 Tables:<br/>• root<br/>• root_data<br/>• root_data_profile"]
        COLS["🏷️ Columns:<br/>• id: INTEGER<br/>• name: VARCHAR<br/>• age: INTEGER"]
        RELS["🔗 Relationships:<br/>• root → root_data<br/>  (one_to_many)<br/>• root_data → profile<br/>  (one_to_one)"]
    end
    
    JSON --> STEP1
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    
    STEP4 --> TABLES
    STEP4 --> COLS
    STEP4 --> RELS
    
    style JSON fill:#e1f5fe
    style TABLES fill:#c8e6c9
    style COLS fill:#c8e6c9
    style RELS fill:#c8e6c9
```

---

## Configuration

### Environment Variables

```mermaid
graph LR
    subgraph "DATABASE"
        DB_URL["DATABASE_URL<br/>postgresql+psycopg2://.."]
    end
    
    subgraph "JWT & SECURITY"
        JWT_SEC["JWT_SECRET"]
        JWT_ALGO["JWT_ALGORITHM<br/>default: HS256"]
        JWT_EXPIRE["ACCESS_TOKEN_<br/>EXPIRE_MINUTES<br/>default: 60"]
    end
    
    subgraph "APPLICATION"
        APP_ENV["APP_ENV<br/>dev/staging/prod"]
        APP_DEBUG["APP_DEBUG<br/>true/false"]
        LOG_LEVEL["LOG_LEVEL<br/>DEBUG/INFO/WARNING"]
    end
    
    subgraph "CACHING"
        REDIS_URL["REDIS_URL<br/>redis://localhost:6379"]
    end
    
    style DB_URL fill:#ffcccc
    style JWT_SEC fill:#ffe0cc
    style JWT_ALGO fill:#ffe0cc
    style JWT_EXPIRE fill:#ffe0cc
    style APP_ENV fill:#fff0cc
    style APP_DEBUG fill:#fff0cc
    style REDIS_URL fill:#fff9c4
```

### Dependency Versions (from pyproject.toml)

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | ≥0.121.3 | Web framework |
| uvicorn | ≥0.38.0 | ASGI server |
| sqlalchemy | ≥2.0.44 | ORM layer |
| psycopg2-binary | ≥2.9.11 | PostgreSQL driver |
| alembic | ≥1.17.2 | Database migrations |
| pydantic | ≥2.12.4 | Data validation |
| pydantic-settings | ≥2.12.0 | Config management |
| python-dotenv | ≥1.2.1 | Environment variables |
| passlib[bcrypt] | ≥1.7.4 | Password hashing |
| python-jose | ≥3.5.0 | JWT tokens |
| redis | ≥7.1.0 | Caching & queues |
| rq | ≥2.6.1 | Background jobs |

---

## Deployment

### Docker Architecture

```mermaid
graph TB
    subgraph "Docker Container"
        direction TB
        BASE["Base Image:<br/>python:3.11-slim"]
        DEPS["Install Dependencies<br/>pip install -r requirements"]
        COPY["Copy App Code"]
        MIGRATE["Run Migrations<br/>alembic upgrade head"]
        START["Start Uvicorn<br/>port 8000"]
    end
    
    subgraph "External Services"
        PG["PostgreSQL<br/>Container"]
        REDIS["Redis<br/>Container"]
    end
    
    subgraph "Host System"
        NETWORK["Docker Network"]
        VOLUMES["Persistent Volumes"]
    end
    
    BASE --> DEPS
    DEPS --> COPY
    COPY --> MIGRATE
    MIGRATE --> START
    
    START -.->|TCP 5432| PG
    START -.->|TCP 6379| REDIS
    START -.->|Mounted| VOLUMES
    
    START --> NETWORK
    PG --> NETWORK
    REDIS --> NETWORK
    
    style START fill:#c8e6c9
    style BASE fill:#fff3e0
    style MIGRATE fill:#fff9c4
```

### Database Migration Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Alembic as Alembic
    participant Models as SQLAlchemy Models
    participant DB as PostgreSQL
    
    Dev->>Models: Modify Model (e.g., add column)
    Dev->>Alembic: alembic revision --autogenerate
    Alembic->>Models: Detect changes
    Alembic->>Alembic: Generate migration script
    
    Dev->>Alembic: alembic upgrade head
    Alembic->>DB: Execute migration
    DB->>DB: ALTER TABLE ...
    
    Alembic-->>Alembic: Update alembic_version
    Alembic-->>Dev: Migration complete
```

---

## Known Issues & Roadmap

### 🔴 Critical Issues

```mermaid
graph TD
    BUG1["❌ Bug: TableColumn.project_id FK<br/>Currently: References inferred_tables<br/>Should: Reference projects table"]
    BUG2["❌ Bug: SchemaInferenceService._relationshps<br/>Typo: should be _relationships"]
    BUG3["❌ Bug: InferredTable missing project_id FK<br/>Type: VARCHAR instead of UUID"]
    BUG4["❌ Bug: UUID instantiation<br/>Missing parentheses: uuid.uuid4 → uuid.uuid4()"]
    BUG5["❌ Bug: Relationship type typo<br/>ont_to_many → one_to_many"]
    BUG6["❌ Bug: TableColumn defaults wrong<br/>is_primary_key: default=True → False<br/>is_foreign_key: default=True → False"]
    
    SECURITY["🔓 Security Issue:<br/>No authentication on API endpoints<br/>JWT config exists but unused<br/>CORS allows all origins"]
    
    style BUG1 fill:#ffcdd2
    style BUG2 fill:#ffcdd2
    style BUG3 fill:#ffcdd2
    style BUG4 fill:#ffcdd2
    style BUG5 fill:#ffcdd2
    style BUG6 fill:#ffcdd2
    style SECURITY fill:#ffcccc
```

### 🟡 Phase 1: Foundation (Weeks 1-3)

```mermaid
graph LR
    PHASE1["🔧 Phase 1: Bug Fixes<br/>& Foundation"]
    
    PHASE1 --> T1["Fix all critical bugs"]
    PHASE1 --> T2["Implement auth endpoints"]
    PHASE1 --> T3["Add error handling"]
    PHASE1 --> T4["Add request validation"]
    
    T1 --> D1["✓ Fix UUID FK refs"]
    T1 --> D2["✓ Fix typos"]
    T1 --> D3["✓ Fix type mappings"]
    
    T2 --> D4["✓ Register endpoint"]
    T2 --> D5["✓ Login endpoint"]
    T2 --> D6["✓ JWT middleware"]
    
    T3 --> D7["✓ Global exception handlers"]
    T3 --> D8["✓ Custom exceptions"]
    
    T4 --> D9["✓ Input validators"]
    T4 --> D10["✓ Error responses"]
    
    style PHASE1 fill:#fff3e0
    style D1 fill:#e8f5e9
    style D2 fill:#e8f5e9
    style D3 fill:#e8f5e9
    style D4 fill:#e8f5e9
    style D5 fill:#e8f5e9
    style D6 fill:#e8f5e9
```

### 🟡 Phase 2: Core Features (Weeks 4-6)

```mermaid
graph LR
    PHASE2["📊 Phase 2: Core<br/>Features"]
    
    PHASE2 --> T1["CRUD Operations"]
    PHASE2 --> T2["SQL Generation"]
    PHASE2 --> T3["Testing Suite"]
    PHASE2 --> T4["Documentation"]
    
    T1 --> D1["✓ Projects CRUD"]
    T1 --> D2["✓ Tables/Columns API"]
    T1 --> D3["✓ Relationships API"]
    
    T2 --> D4["✓ SQL generation"]
    T2 --> D5["✓ Query builder"]
    T2 --> D6["✓ Execute endpoint"]
    
    T3 --> D7["✓ Unit tests"]
    T3 --> D8["✓ Integration tests"]
    T3 --> D9["✓ 80%+ coverage"]
    
    T4 --> D10["✓ API docs"]
    T4 --> D11["✓ Schema docs"]
    
    style PHASE2 fill:#fff3e0
    style D1 fill:#e8f5e9
```

### 🟡 Phase 3: Production (Weeks 7-9)

```mermaid
graph LR
    PHASE3["🚀 Phase 3:<br/>Production<br/>Readiness"]
    
    PHASE3 --> T1["DevOps"]
    PHASE3 --> T2["Monitoring"]
    PHASE3 --> T3["Performance"]
    PHASE3 --> T4["Security"]
    
    T1 --> D1["✓ Dockerfile"]
    T1 --> D2["✓ docker-compose"]
    T1 --> D3["✓ CI/CD pipeline"]
    
    T2 --> D4["✓ Logging"]
    T2 --> D5["✓ Metrics"]
    T2 --> D6["✓ Health checks"]
    
    T3 --> D7["✓ Query optimization"]
    T3 --> D8["✓ Caching"]
    T3 --> D9["✓ Connection pooling"]
    
    T4 --> D10["✓ Rate limiting"]
    T4 --> D11["✓ Input sanitization"]
    T4 --> D12["✓ CORS hardening"]
    
    style PHASE3 fill:#fff3e0
    style D1 fill:#e8f5e9
```

---

## Appendix: Code Quality Metrics

### Current Status Dashboard

```mermaid
graph TB
    STATUS["📊 Project Status"]
    
    COMPLETE["✅ Complete<br/>- Database schema designed<br/>- Core inference logic<br/>- API framework setup"]
    
    PARTIAL["⚠️ Partial<br/>- API endpoints (basic)<br/>- ORM integration<br/>- Error handling"]
    
    MISSING["❌ Missing<br/>- Authentication system<br/>- Comprehensive testing<br/>- Production deployment<br/>- Monitoring & logging<br/>- Rate limiting"]
    
    STATUS --> COMPLETE
    STATUS --> PARTIAL
    STATUS --> MISSING
    
    METRICS["Codebase Metrics:<br/>- Files: 12<br/>- Models: 8<br/>- Endpoints: 3<br/>- Services: 1<br/>- Test Coverage: 0%<br/>- Type hints: 40%"]
    
    STATUS --> METRICS
    
    style STATUS fill:#fff9c4
    style COMPLETE fill:#c8e6c9
    style PARTIAL fill:#fff3e0
    style MISSING fill:#ffcdd2
    style METRICS fill:#e1f5fe
```

---

## Contact & Support

For questions or contributions, refer to the project repository and documentation.

**Last Updated:** November 23, 2025  
**Status:** Development (Pre-Production)  
**Maintainer:** Development Team
