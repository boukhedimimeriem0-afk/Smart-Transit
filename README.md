# Smart Transit and QR Ticketing System

## 1. Project Overview

Smart Transit and QR Ticketing System is a distributed application designed to manage public transportation ticket bookings and QR code validation.

The system allows users to book tickets, receive QR codes, and validate their tickets during transportation.

## 2. Main Features

- Ticket booking management.
- QR code generation for booked tickets.
- QR code validation.
- Prevention of duplicate ticket validation.
- Persistent storage using PostgreSQL.

## 3. Technologies

| Technology | Purpose |
|---|---|
| Python / FastAPI | Backend services |
| PostgreSQL | Database |
| Docker | Application containerization |
| Docker Compose | Multi-container management |
| Git / GitHub | Version control and collaboration |
| Jenkins | CI/CD automation |
| Docker Hub | Container image registry |
| Kubernetes (Minikube) | Application orchestration |

## 4. System Architecture

The application is organized into two main services:

- **Booking Service:** manages bookings and generates QR codes.
- **Validation Service:** validates QR tickets and prevents duplicate use.

PostgreSQL is used for persistent data storage.

## 5. Project Structure

```text
Smart-Transit/
├── booking-service/
├── validation-service/
├── db/
├── k8s/
├── docs/
├── docker-compose.yml
├── Jenkinsfile
├── README.md
└── .gitignore
```

## 6. CI/CD Workflow

1. Developers push code to GitHub.
2. Jenkins retrieves the source code.
3. Jenkins builds the application and runs tests.
4. Docker images are built and tagged.
5. Images are published to Docker Hub.
6. Kubernetes deploys the application.

## 7. Team Organization

| Student | Responsibility |
|---|---|
| Student 1 | Application and API development |
| Student 2 | Database and PostgreSQL |
| Student 3 | Docker and Docker Compose |
| Student 4 | GitHub, Jenkins and CI/CD |
| Student 5 | Kubernetes and monitoring |

## 8. Repository Branches

- `main`: protected main branch.
- `dev`: development and integration branch.

Changes should be submitted through Pull Requests before merging into `main`.

## 9. Project Status

Currently under development.

## 10. Docker Setup and Execution

### Prerequisites

Make sure the following tools are installed:

- Docker Desktop
- Docker Compose

### Environment Configuration

Create a `.env` file in the project root directory.

Configure the following database variables:

```env
DB_HOST=db
DB_PORT=5432
DB_NAME=transit
DB_USER=transit
DB_PASSWORD=your_password
BOOKING_SERVICE_URL=http://booking-service:8000
```

Replace `your_password` with your own database password.

**Important:** Do not commit the `.env` file to GitHub. Keep database credentials private.

### Build and Start the Application

From the project root directory, run:

```bash
docker compose up -d --build
```

This command builds the Docker images and starts the following services:

- PostgreSQL Database
- Booking Service
- Validation Service

### Check Running Containers

To check the status of the containers, run:

```bash
docker compose ps
```

Make sure all three services are running and PostgreSQL reports a healthy status.

### Access the APIs

Once the containers are running, access the interactive API documentation:

- **Booking API:** http://localhost:8000/docs
- **Validation API:** http://localhost:8001/docs

### Health Checks

The health endpoints can be accessed using:

- Booking Service: http://localhost:8000/health
- Validation Service: http://localhost:8001/health

A successful response should contain `"status": "ok"`.

### Stop the Application

To stop and remove the containers and network, run:

```bash
docker compose down
```

The PostgreSQL database volume is preserved, so the stored data remains available when the application is started again.

To remove the database volume and its stored data as well, run:

```bash
docker compose down -v
```

**Warning:** The `-v` option deletes the persistent database volume and its data.