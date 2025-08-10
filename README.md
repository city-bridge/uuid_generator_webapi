# UUID Generator WebAPI
Service that generates UUIDs using WebAPI.

## Overview

- Provides WebAPI for UUID generation
- Records UUID generation information to database
  - UUID
  - Generation timestamp
  - Generator information (with database management)
- Manages generators in database
  - Generator registration and management
  - Generator metadata (name, description)
  - Generator UUID creation is also recorded in uuid_records

## API Endpoints

### Generate UUID
- **Endpoint**: `POST /api/uuid/generate`
- **Description**: Generates a new UUID and stores it in the database
- **Request Body**: 
  ```json
  {
    "generator_uuid": "string (optional)"
  }
  ```
- **Behavior**:
  - If `generator_uuid` is provided and exists, use that generator
  - If `generator_uuid` is not provided or null, use system generator (ID=1)
  - If provided `generator_uuid` does not exist, return error
- **Response**:
  ```json
  {
    "uuid": "string",
    "timestamp": "datetime",
    "generator": {
      "id": "number",
      "uuid": "string",
      "name": "string",
      "description": "string"
    }
  }
  ```

### Get UUID History
- **Endpoint**: `GET /api/uuid/history`
- **Description**: Retrieves UUID generation history
- **Query Parameters**:
  - `limit`: Number of records to return (default: 100)
  - `offset`: Number of records to skip (default: 0)
  - `generator_id`: Filter by generator ID
  - `generator_uuid`: Filter by generator UUID
- **Response**:
  ```json
  {
    "data": [
      {
        "uuid": "string",
        "timestamp": "datetime",
        "generator": {
          "id": "number",
          "uuid": "string",
          "name": "string",
          "description": "string"
        }
      }
    ],
    "total": "number"
  }
  ```

### Generator Management

#### Register Generator
- **Endpoint**: `POST /api/generators`
- **Description**: Registers a new generator and records the generator UUID creation
- **Request Body**:
  ```json
  {
    "name": "string (required)",
    "description": "string (optional)"
  }
  ```
- **Behavior**:
  - Generates a new UUID for the generator
  - Creates a new generator record in `generators` table
  - Records the generator UUID creation in `uuid_records` table using system generator (ID=1)
- **Response**:
  ```json
  {
    "id": "number",
    "uuid": "string",
    "name": "string",
    "description": "string",
    "created_at": "datetime"
  }
  ```

#### Get Generators
- **Endpoint**: `GET /api/generators`
- **Description**: Retrieves list of generators
- **Query Parameters**:
  - `limit`: Number of records to return (default: 100)
  - `offset`: Number of records to skip (default: 0)
- **Response**:
  ```json
  {
    "data": [
      {
        "id": "number",
        "uuid": "string",
        "name": "string",
        "description": "string",
        "created_at": "datetime"
      }
    ],
    "total": "number"
  }
  ```

#### Update Generator
- **Endpoint**: `PUT /api/generators/{uuid}`
- **Description**: Updates generator information by UUID
- **Path Parameters**:
  - `uuid`: Generator UUID (string, required)
- **Request Body**:
  ```json
  {
    "name": "string (optional)",
    "description": "string (optional)"
  }
  ```
- **Response**:
  ```json
  {
    "id": "number",
    "uuid": "string",
    "name": "string",
    "description": "string",
    "updated_at": "datetime"
  }
  ```
- **Restrictions**:
  - System generator (ID=1) name cannot be changed from "SYSTEM"
  - Returns `400 Bad Request` if attempting to change system generator name

#### Delete Generator
- **Endpoint**: `DELETE /api/generators/{uuid}`
- **Description**: Deletes a generator permanently by UUID
- **Path Parameters**:
  - `uuid`: Generator UUID (string, required)
- **Response**: `204 No Content`
- **Restrictions**:
  - System generator (ID=1, name="SYSTEM") cannot be deleted
  - Returns `400 Bad Request` if attempting to delete system generator

## System Initialization

### Default System Generator
- **ID**: `1` (fixed system generator ID)
- **UUID**: Generated during first system startup
- **Name**: `"SYSTEM"` (immutable)
- **Description**: `"Default system generator"`

### Initialization Process
1. On first application startup, check if generator with ID=1 exists
2. If not exists, create system generator with:
   - ID: 1
   - UUID: Generate new UUID
   - Name: "SYSTEM"
   - Description: "Default system generator"
3. Record the system generator UUID creation in `uuid_records` table with generator_id=1 (self-reference)
4. All subsequent UUIDs generated without specifying a generator will use this system generator (ID=1)

### System Generator Protection
- System generator (ID=1) is protected and cannot be deleted
- System generator name "SYSTEM" cannot be changed
- System generator description can be updated if needed

## Database Specification

### Table: generators

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for the generator |
| uuid | VARCHAR(36) | NOT NULL, UNIQUE | UUID for the generator |
| name | VARCHAR(255) | NOT NULL, UNIQUE | Generator name/identifier |
| description | TEXT | NULL | Description of the generator |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Generator registration timestamp |
| updated_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Generator last update timestamp |

### Table: uuid_records

| Column Name | Data Type | Constraints | Description |
|-------------|-----------|-------------|-------------|
| id | BIGINT | PRIMARY KEY, AUTO_INCREMENT | Unique identifier for the record |
| uuid | VARCHAR(36) | NOT NULL, UNIQUE | Generated UUID in standard format |
| timestamp | DATETIME | NOT NULL | UUID generation timestamp |
| generator_id | BIGINT | NULL, FOREIGN KEY REFERENCES generators(id) | Reference to the generator |
| created_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP | Record creation timestamp |
| updated_at | DATETIME | NOT NULL, DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP | Record last update timestamp |

### Indexes

#### generators table
- Primary key on `id`
- Unique index on `uuid`
- Unique index on `name`

#### uuid_records table
- Primary key on `id`
- Unique index on `uuid`
- Index on `timestamp` for efficient time-based queries
- Index on `generator_id` for filtering by generator
- Foreign key constraint on `generator_id` references `generators(id)`

### Database Engine
- **Required**: MySQL 8.0+
- **Charset**: UTF-8 (utf8mb4)
- **Collation**: utf8mb4_unicode_ci
- **Engine**: InnoDB
- **Time Zone**: UTC recommended for timestamp fields

## Technology Stack

- **Framework**: FastAPI
- **Database**: MySQL 8.0+
- **ORM**: SQLAlchemy
- **Database Driver**: PyMySQL
- **UUID Generation**: Python uuid module

## Development Setup

### Requirements
- Python 3.11+
- MySQL 8.0+

### Key Dependencies
```
fastapi
uvicorn
sqlalchemy
pymysql
```

### Configuration

#### Configuration File (config.json)
```json
{
  "database": {
    "url": "mysql+pymysql://username:password@localhost:3306/uuid_generator"
  },
  "server": {
    "host": "0.0.0.0",
    "port": 8000
  }
}
```

#### Configuration File Path
- Default: `config.json`
- Specify via: `--config` option

### Application Startup

#### Command Line Usage
```bash
# Using default config file (config.json)
python uuid_generator.py

# Specifying custom config file
python uuid_generator.py --config /path/to/config.json
```

### Project Structure
```
uuid_generator_webapi/
├── uuid_generator.py      # Complete application implementation
├── requirements.txt       # Python dependencies for server
├── config.json           # Configuration file
├── logs/                 # Application logs (auto-created)
├── uuid_client.py        # Python client library
├── client_sample.py      # Python client sample/demo
└── requirements_client.txt # Python dependencies for client
```

## Client Samples

This project includes sample client implementations to demonstrate how to interact with the UUID Generator WebAPI.

### Python Client Sample

The project includes a Python client library (`uuid_client.py`) and sample usage implementation (`client_sample.py`) to demonstrate how to interact with the API programmatically.

#### Components
- **`uuid_client.py`**: Core client library with `UuidGeneratorClient` class
- **`client_sample.py`**: Sample implementation and interactive demo

#### Installation
```bash
pip install -r requirements_client.txt
```

#### Usage

**Interactive Mode (default):**
```bash
python client_sample.py
```

**Demo Mode:**
```bash
python client_sample.py --demo
```

#### Features
- Generate UUIDs with system or custom generators
- Create, update, and delete generators
- Retrieve UUID generation history
- Interactive command-line interface
- Demo mode for quick testing

#### Example Code
```python
from uuid_client import UuidGeneratorClient

# Initialize client
client = UuidGeneratorClient("http://localhost:8000")

# Generate UUID
result = client.generate_uuid()
print(f"Generated UUID: {result['uuid']}")

# Create generator
generator = client.create_generator("My Generator", "Description")
print(f"Created generator: {generator['name']}")

# Generate UUID with specific generator
result = client.generate_uuid(generator['uuid'])
print(f"Generated UUID: {result['uuid']}")
```

## Client Implementation Guidelines

When implementing your own client, consider the following:

1. **Error Handling**: Always handle HTTP errors and network issues
2. **Authentication**: Add appropriate authentication headers if required
3. **Rate Limiting**: Implement appropriate rate limiting for production use
4. **Logging**: Log API interactions for debugging and monitoring
5. **Configuration**: Make the API base URL configurable
6. **Validation**: Validate inputs before sending requests to the API

### API Integration Examples

#### JavaScript/Node.js
```javascript
const axios = require('axios');

async function generateUUID(baseUrl, generatorUuid = null) {
    try {
        const response = await axios.post(`${baseUrl}/api/uuid/generate`, {
            generator_uuid: generatorUuid
        });
        return response.data;
    } catch (error) {
        console.error('Error generating UUID:', error.response?.data || error.message);
        return null;
    }
}
```

#### cURL
```bash
# Generate UUID with system generator
curl -X POST "http://localhost:8000/api/uuid/generate" \
     -H "Content-Type: application/json" \
     -d "{}"

# Create generator
curl -X POST "http://localhost:8000/api/generators" \
     -H "Content-Type: application/json" \
     -d '{"name": "My Generator", "description": "Test generator"}'

# Get UUID history
curl -X GET "http://localhost:8000/api/uuid/history?limit=10"
```

