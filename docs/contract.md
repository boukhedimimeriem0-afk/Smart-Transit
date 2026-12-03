\# Technical Contract – Smart Transit and QR Ticketing System



\## 1. Project Overview



This document defines the technical agreements between the five team members working on the Smart Transit and QR Ticketing System.



Its purpose is to ensure that all application components communicate correctly and follow the same technical configuration.



\## 2. Team Responsibilities



| Student | Responsibility |

|---|---|

| Student 1 | Booking API, QR Generator and Validation Service |

| Student 2 | PostgreSQL database and data management |

| Student 3 | Dockerfiles and Docker Compose |

| Student 4 | GitHub, Jenkins and CI/CD pipeline |

| Student 5 | Kubernetes deployment and monitoring |



\## 3. System Architecture



The application consists of the following components:



\### 3.1 Booking Service

\- Manages ticket bookings.

\- Generates QR codes for tickets.

\- Communicates with PostgreSQL.



\### 3.2 Validation Service

\- Receives QR ticket information.

\- Checks ticket validity.

\- Prevents duplicate ticket validation.



\### 3.3 PostgreSQL Database

\- Stores booking information.

\- Stores ticket information.

\- Maintains validation records.



\## 4. Network Configuration



The following ports are proposed for the application:



| Component | Port |

|---|---:|

| Booking Service | 8000 |

| Validation Service | 8001 |

| PostgreSQL | 5432 |



These ports must be confirmed by the development and Docker team before final integration.



\## 5. API Contract



Student 1 is responsible for defining and documenting the API endpoints.



\### Booking Service



| Method | Endpoint | Purpose |

|---|---|---|

| POST | To be defined | Create a booking |

| GET | To be defined | Retrieve booking information |

| GET | To be defined | Retrieve or generate a QR code |



\### Validation Service



| Method | Endpoint | Purpose |

|---|---|---|

| POST | To be defined | Validate a QR ticket |



The exact endpoint paths, request formats and response formats must be documented by Student 1.



\## 6. Database Contract



Student 2 is responsible for the PostgreSQL database.



The database configuration includes:



\- Database name: `transit` (proposed).

\- Database port: `5432`.

\- Tables for bookings, tickets and validation records.

\- Primary keys and foreign key relationships.

\- Persistent data storage.



The final database schema must be shared with the team.



\## 7. Environment Variables



The following environment variables are planned:



| Variable | Description |

|---|---|

| DB\_HOST | PostgreSQL hostname |

| DB\_PORT | PostgreSQL port |

| DB\_NAME | Database name |

| DB\_USER | Database username |

| DB\_PASSWORD | Database password |

| BOOKING\_SERVICE\_URL | Booking Service address |

| VALIDATION\_SERVICE\_URL | Validation Service address |



Sensitive credentials must be stored securely and must never be committed to GitHub.



\## 8. Docker Configuration



Student 3 is responsible for containerization.



Responsibilities include:



\- Creating a Dockerfile for each application service.

\- Creating the Docker Compose configuration.

\- Configuring communication between containers.

\- Connecting application services to PostgreSQL.

\- Testing the complete application using Docker Compose.



\## 9. CI/CD Configuration



Student 4 is responsible for the continuous integration and continuous deployment process.



The CI/CD workflow uses GitHub, Jenkins and Docker Hub.



The Jenkins pipeline contains the following stages:



1\. Checkout: retrieve source code from GitHub.

2\. Build: prepare the application.

3\. Test: execute automated tests.

4\. Build Images: build Docker images.

5\. Tag: assign image versions.

6\. Push: publish images to Docker Hub.

7\. Deploy: deploy the application to Kubernetes.



\## 10. Kubernetes Configuration



Student 5 is responsible for Kubernetes deployment.



Responsibilities include:



\- Creating Kubernetes Deployments.

\- Configuring Kubernetes Services.

\- Managing ConfigMaps and Secrets.

\- Configuring persistent storage when required.

\- Deploying Docker images from Docker Hub.

\- Testing scaling and recovery of Pods.



\## 11. Git Collaboration Rules



The team follows these Git collaboration rules:



\- `main`: protected main branch.

\- `dev`: shared development branch.

\- Each student works on assigned tasks.

\- Changes are committed and pushed to GitHub.

\- Pull Requests are required before merging into `main`.

\- Team members must communicate before modifying shared configurations.



\## 12. Integration and Testing



Before final delivery, the team must verify:



\- Booking Service works correctly.

\- QR codes are generated successfully.

\- PostgreSQL stores booking information.

\- Validation Service accepts valid tickets.

\- Duplicate ticket validation is prevented.

\- Docker Compose starts the application.

\- Jenkins executes the CI/CD pipeline.

\- Docker images are published successfully.

\- Kubernetes deploys the application correctly.



\## 13. Pending Technical Decisions



The following details must be confirmed by the team:



\- \[ ] Final API endpoints and request/response formats.

\- \[ ] Final PostgreSQL schema and table names.

\- \[ ] Final service ports.

\- \[ ] Docker image names and tags.

\- \[ ] Environment variable configuration.

\- \[ ] Kubernetes deployment configuration.



\*\*Document Status:\*\* Initial version – Pending team validation.

