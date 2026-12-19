
# QueryMind AI - System Architecture

## Backend Framework
FastAPI

## Database
PostgreSQL

## Database Integration
SQLAlchemy with Psycopg

## Configuration
Pydantic Settings and environment variables

## Current Backend Components

1. FastAPI application
2. Application configuration
3. PostgreSQL connection manager
4. Database health-check endpoint

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | Application status |
| GET | /health | API health |
| GET | /health/database | Database connectivity |

## Next Components

- Question Analyzer
- Ambiguity Detector
- Clarification Manager
- Schema Retriever
- SQL Generator
- SQL Validator
- Query Executor
- Response Generator
