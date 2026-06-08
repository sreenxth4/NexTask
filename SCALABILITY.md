# Scalability Design Notes — NexTask API

This document outlines the scalability strategy for NexTask, covering how the system can evolve from a single-server deployment to a distributed, high-throughput architecture.

---

## 1. Microservices Architecture

The current monolithic FastAPI application is designed with a **clean separation of concerns** (auth, tasks, users modules), making it straightforward to split into independent microservices:

- **Auth Service**: Handles user registration, login, JWT issuance, and token refresh. Can be deployed independently and scaled based on authentication load.
- **Task Service**: Handles all task CRUD operations. Can be scaled horizontally based on write/read patterns.
- **API Gateway**: An Nginx or Kong gateway routes incoming requests to the appropriate service, handles SSL termination, and enforces rate limiting.

This split enables independent deployment, scaling, and fault isolation for each domain.

---

## 2. Caching with Redis

Redis can be introduced as a caching layer to reduce database load:

- **Task List Caching**: Cache task list responses per user with a TTL of 60 seconds. This reduces DB reads by ~70% under high load for read-heavy workloads.
- **User Session Cache**: Cache user profile data after JWT validation to avoid repeated DB lookups on every authenticated request.
- **Cache Invalidation**: Implement write-through invalidation — when a task is created, updated, or deleted, the corresponding cache keys are invalidated immediately.

Expected impact: 3-5x reduction in database queries under typical usage patterns.

---

## 3. Horizontal Scaling with Nginx

FastAPI's stateless design (JWT-based auth) enables seamless horizontal scaling:

- **Multiple Workers**: Run multiple Uvicorn workers per instance using `gunicorn -w 4 -k uvicorn.workers.UvicornWorker`.
- **Load Balancer**: Place an Nginx reverse proxy in front of multiple FastAPI instances, distributing requests via round-robin or least-connections.
- **No Sticky Sessions**: Since JWT tokens are self-contained and stateless, any instance can serve any request — no session affinity required.
- **Auto-scaling**: Deploy behind a cloud load balancer (AWS ALB, GCP LB) with auto-scaling groups based on CPU/memory metrics.

---

## 4. Async Database Connections

For high-throughput scenarios, switch from synchronous to async database access:

- **asyncpg**: Replace the synchronous psycopg2 driver with asyncpg for PostgreSQL, enabling non-blocking database I/O.
- **SQLAlchemy Async**: Use SQLAlchemy's async engine (`create_async_engine`) with `AsyncSession` for fully async database operations.
- **Connection Pooling**: Configure async connection pools to handle 10x more concurrent connections without blocking the event loop.
- **Impact**: Enables handling thousands of concurrent requests per worker without thread exhaustion.

---

## 5. Background Jobs with Celery + Redis

For operations that don't need immediate response, offload to background workers:

- **Task Deadline Notifications**: Celery workers can check for upcoming task deadlines and send email notifications without blocking API response time.
- **Data Aggregation**: Generate daily/weekly task completion reports asynchronously.
- **Bulk Operations**: Handle bulk task imports or exports in the background.
- **Architecture**: Celery workers consume tasks from a Redis message queue, with results stored back in Redis or the database.

This pattern keeps API response times under 100ms while handling complex operations asynchronously.

---

## Summary

| Strategy                | Impact                          | Complexity |
|-------------------------|---------------------------------|:----------:|
| Microservices split     | Independent scaling & deployment| Medium     |
| Redis caching           | 3-5x fewer DB queries           | Low        |
| Horizontal scaling      | Linear throughput increase       | Low        |
| Async DB (asyncpg)      | 10x concurrent connections       | Medium     |
| Background jobs (Celery)| Sub-100ms API responses          | Medium     |

The current codebase is **production-ready** for moderate traffic and designed to evolve into a fully distributed system as demand grows.
