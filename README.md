# Stock Prices

A FastAPI-based CRUD API for managing stock prices with background data 
pipeline processing. The project demonstrates a microservices architecture 
using a Polylith monorepo structure with shared components.

## High-Level Architecture

This project implements a distributed data pipeline with 
the following independent runtime applications:

### Applications

1. **API (`projects/api`)** - FastAPI, CRUD API
   - CRUD operations for stock prices
   - Transfer job management

2. **Pull Cron (`projects/pull_cron`)** - Background scheduler
   - Picks transfer jobs from the database
   - Fetches stock prices from Yahoo Finance API
   - Transforms and publishes data to Kafka topics

3. **Load Consumer (`projects/load_consumer`)** - Kafka consumer
   - Consumes messages from Kafka topics
   - Persists stock price records to PostgreSQL database

### Architecture Flow
- User manually creates (or updates, or deletes) stock price(s) via API
- User creates transfer job(s) via API
- Pull cron fetches stock prices from Yahoo Finance API, 
  based on the transfer job(s), transforms them, and publishes them to Kafka
- Load consumer consumes messages from Pull cron, via Kafka,
  and persists stock price records to the database

### Polylith Monorepo Structure

The project uses **Polylith architecture** 
to share components across applications while maintaining modularity:

- **`bases/`** - Application entry points (API, pull_cron, load_consumer)
- **`components/`** - Shared business logic (clients, database, services, broker)
- **`projects/`** - Runtime applications (api, pull_cron, load_consumer, db_migrations)

All three applications run in **separate runtimes** 
but share common components through the monorepo structure.

For more information about Polylith:
- [High-level documentation](https://polylith.gitbook.io/polylith)
- [Python Polylith](https://github.com/DavidVujic/python-polylith)

## Prerequisites

- Python 3.13
- UV package manager
- Docker & Docker Compose (optional)
- PostgreSQL (can run with Docker)
- Kafka (can run with Docker)

## Installation

### 1. Install UV Package Manager

For installation options, visit:
https://docs.astral.sh/uv/getting-started/installation/

### 2. Sync Dependencies

```shell
    uv sync --all-packages
```

## Configuration

### Environment Variables

Each application requires environment configuration. 
Configuration files are located in:
- `projects/api/.env`
- `projects/pull_cron/.env`
- `projects/load_consumer/.env`

**Note:** Each project directory contains a file.
Copy these to and adjust values as needed: `.env.example` `.env`

```shell
    cp projects/api/.env.example projects/api/.env
    cp projects/pull_cron/.env.example projects/pull_cron/.env
    cp projects/load_consumer/.env.example projects/load_consumer/.env
```

Environment variables override default values defined in 
`bases/{app}/constants.py`.

### Infrastructure Setup

#### Option 1: Using Docker Compose (Recommended)
Use the provided Makefile commands to run PostgreSQL and Kafka with Docker:
```shell
    make dev-postgres-up
    make dev-kafka-up
```

#### Option 2: Local Instances
If you have local PostgreSQL and Kafka instances, 
configure the connection details in each application's `.env`file,

e.g:

```
DATABASE_URL=<your-postgres-url>
KAFKA_BOOTSTRAP_SERVERS=<your-kafka-url>
```

## Running the Project

### Using Makefile
The Makefile provides convenient commands for common tasks:

```
# Run all three applications (in separate terminals)
make run-api            # Starts FastAPI server
make run-pull-cron      # Starts background scheduler
make run-load-consumer  # Starts Kafka consumer

# Run tests
make test

# Code quality
make lint
make format
```

## Design Decisions & Trade-offs

### 1. Polylith Monorepo
**Decision:** Use Polylith architecture for code reuse and modularity.
**Benefits:**
- Share components (database, clients, services) across applications
- Easier refactoring and dependency management
- Simplified testing with shared test utilities

**Trade-offs:**
- Learning curve for developers unfamiliar with Polylith
- All applications must be in the same repository

### 2. Kafka for Event Streaming
**Decision:** Use Kafka as message broker between Pull Cron and Load Consumer.
**Benefits:**
- Decouples data extraction from persistence
- Built-in message durability and replay capabilities
- Scalable processing (can add multiple consumers)
- Fault tolerance (messages aren't lost if the consumer is down)

**Trade-offs:**
- Additional infrastructure complexity
- Eventual consistency (small delay between data fetch and DB persistence)

### 3. Separate Runtimes
**Decision:** Run API, Pull Cron, and Load Consumer as independent processes.
**Benefits:**
- Independent scaling (scale API separately from background jobs)
- Fault isolation (one service failure doesn't crash others)
- Different resource requirements per service
- Easier deployment and monitoring

**Trade-offs:**
- More complex local development setup
- Need to manage multiple processes
- Requires inter-process communication (Kafka, Database)

### 4. AsyncIO Throughout
**Decision:** Apps are async, using asyncio, AsyncClient (httpx), 
AsyncSession (SQLAlchemy) and AIOKafkaConsumer, AIOKafkaProducer (aiokafka).
**Benefits:**
- High concurrency with low resource usage
- Non-blocking I/O for database, message streaming, and HTTP calls
- Better performance for I/O-bound operations

**Trade-offs:**
- More complex debugging
- All dependencies must support async

### 5. Transfer Job Queue Pattern
**Decision:** Store transfer jobs in database, picked by scheduled cron.
**Benefits:**
- Persistent job queue (survives restarts)
- Simple scheduling with APScheduler
- Can prioritize or filter jobs with SQL queries

**Trade-offs:**
- Database as bottleneck for high-frequency jobs
- Polling overhead (checks database every N seconds)
- Could use dedicated job queue (e.g., Celery) for more features

## API Documentation
Once the API is running, visit:
- Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
- ReDoc: [http://localhost:8000/redoc](http://localhost:8000/redoc)

## License

MIT License - see [LICENSE](LICENSE) file for details.
