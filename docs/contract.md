# Technical Contract – Smart Transit and QR Ticketing System

## 1. Project Overview

This document defines the technical agreements between the five team members working on the Smart Transit and QR Ticketing System.

Its purpose is to ensure that all application components communicate correctly and follow the same technical configuration.

## 2. Team Responsibilities

| Student | Responsibility |
|---|---|
| Student 1 | Booking API, QR Generator and Validation Service |
| Student 2 | PostgreSQL database and data management |
| Student 3 | Dockerfiles and Docker Compose |
| Student 4 | GitHub, Jenkins and CI/CD pipeline |
| Student 5 | Kubernetes deployment and monitoring |

## 3. System Architecture

The application consists of the following components:

### 3.1 Booking Service

- Manages ticket bookings.

- Generates QR codes for tickets.

- Communicates with PostgreSQL.

### 3.2 Validation Service

- Receives QR ticket information.

- Checks ticket validity.

- Prevents duplicate ticket validation.

### 3.3 PostgreSQL Database

- Stores booking information.

- Stores ticket information.

- Maintains validation records.

## 4. Network Configuration

The application uses the following ports:

| Component | Port |
|---|---:|
| Booking Service | 8000 |
| Validation Service | 8001 |
| PostgreSQL | 5432 |

The same ports are used with Docker Compose and Kubernetes.

## 5. API Contract

Student 1 is responsible for defining and documenting the API endpoints.

### Booking Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/bookings` | Create a booking and its ticket |
| GET | `/bookings/{booking_id}` | Retrieve booking information |
| GET | `/tickets/{ticket_id}` | Retrieve a ticket and its status |
| GET | `/tickets/{ticket_id}/qr` | Retrieve the QR code (PNG image) |

### Validation Service

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/validate` | Validate a QR ticket (200 valid, 404 unknown, 409 already used) |
| GET | `/validations` | List the validations |
| GET | `/stats` | Validation statistics |

Both services also expose `/health` and `/ready`. Request and response formats are documented in `docs/api-contract.md`.

## 6. Database Contract

Student 2 is responsible for the PostgreSQL database.

The database configuration includes:

- Database name: `transit`, user `transit` (PostgreSQL 16).

- Database port: `5432`.

- Tables `bookings`, `tickets` and `validations`.

- Primary keys and foreign key relationships.

- Persistent data storage.

The schema is defined in `db/init.sql`.

## 7. Environment Variables

The services read the following environment variables:

| Variable | Description |
|---|---|
| DB_HOST | PostgreSQL hostname |
| DB_PORT | PostgreSQL port |
| DB_NAME | Database name |
| DB_USER | Database username |
| DB_PASSWORD | Database password |
| BOOKING_SERVICE_URL | Booking Service address, used by the Validation Service |
| BOOKING_TIMEOUT_SECONDS | Timeout for calls to the Booking Service (optional, default 3 s) |

Sensitive credentials must be stored securely and must never be committed to GitHub.

## 8. Docker Configuration

Student 3 is responsible for containerization.

Responsibilities include:

- Creating a Dockerfile for each application service.

- Creating the Docker Compose configuration.

- Configuring communication between containers.

- Connecting application services to PostgreSQL.

- Testing the complete application using Docker Compose.

## 9. CI/CD Configuration

Student 4 is responsible for the continuous integration and continuous deployment process.

The CI/CD workflow uses GitHub, Jenkins and Docker Hub.

The Jenkins pipeline contains the following stages:

1. Checkout: retrieve source code from GitHub.

2. Build: prepare the application.

3. Test: execute automated tests.

4. Build Images: build Docker images.

5. Tag: assign image versions.

6. Push: publish images to Docker Hub.

7. Deploy: deploy the application to Kubernetes.

## 10. Kubernetes Configuration

Student 5 is responsible for Kubernetes deployment.

Responsibilities include:

- Creating Kubernetes Deployments.

- Configuring Kubernetes Services.

- Managing ConfigMaps and Secrets.

- Configuring persistent storage when required.

- Deploying Docker images from Docker Hub.

- Testing scaling and recovery of Pods.

## 11. Git Collaboration Rules

The team follows these Git collaboration rules:

- `main`: protected main branch.

- `dev`: shared development branch.

- Each student works on assigned tasks.

- Changes are committed and pushed to GitHub.

- Pull Requests are required before merging into `main`.

- Team members must communicate before modifying shared configurations.

## 12. Integration and Testing

Before final delivery, the team must verify:

- Booking Service works correctly.

- QR codes are generated successfully.

- PostgreSQL stores booking information.

- Validation Service accepts valid tickets.

- Duplicate ticket validation is prevented.

- Docker Compose starts the application.

- Jenkins executes the CI/CD pipeline.

- Docker images are published successfully.

- Kubernetes deploys the application correctly.

## 13. Technical Decisions (final)

- [x] API endpoints: Booking Service (8000) `POST /bookings`, `GET /bookings/{booking_id}`, `GET /tickets/{ticket_id}`, `GET /tickets/{ticket_id}/qr`; Validation Service (8001) `POST /validate`, `GET /validations`, `GET /stats`; both expose `/health` and `/ready`. Request and response formats: `docs/api-contract.md`.
- [x] PostgreSQL 16, database `transit`, user `transit`, tables `bookings`, `tickets` and `validations` (schema in `db/init.sql`).
- [x] Service ports: 8000 (Booking), 8001 (Validation), 5432 (PostgreSQL).
- [x] Docker images: `meriemboukhedimi172/smart-transit-booking` and `meriemboukhedimi172/smart-transit-validation`, tagged by Jenkins with the short commit ID.
- [x] Environment variables: `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `BOOKING_SERVICE_URL` (optional: `BOOKING_TIMEOUT_SECONDS`, default 3 s).
- [x] Kubernetes: namespace `smart-transit`, 2 replicas per service, NodePort 30080 / 30081, HPA from 2 to 5 replicas, 1 Gi volume for PostgreSQL (see `k8s/README.md`).

**Document Status:** Final version – validated by the team.
