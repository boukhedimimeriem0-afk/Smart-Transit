# \# Smart Transit and QR Ticketing System

# 

# \## 1. Project Overview

# 

# Smart Transit and QR Ticketing System is a distributed application designed to manage public transportation ticket bookings and QR code validation.

# 

# The system allows users to book tickets, receive QR codes, and validate their tickets during transportation.

# 

# \## 2. Main Features

# 

# \- Ticket booking management.

# \- QR code generation for booked tickets.

# \- QR code validation.

# \- Prevention of duplicate ticket validation.

# \- Persistent storage using PostgreSQL.

# 

# \## 3. Technologies

# 

# | Technology | Purpose |

# |---|---|

# | Python / FastAPI | Backend services |

# | PostgreSQL | Database |

# | Docker | Application containerization |

# | Docker Compose | Multi-container management |

# | Git / GitHub | Version control and collaboration |

# | Jenkins | CI/CD automation |

# | Docker Hub | Container image registry |

# | Kubernetes (Minikube) | Application orchestration |

# 

# \## 4. System Architecture

# 

# The application is organized into two main services:

# 

# \- \*\*Booking Service:\*\* manages bookings and generates QR codes.

# \- \*\*Validation Service:\*\* validates QR tickets and prevents duplicate use.

# 

# PostgreSQL is used for persistent data storage.

# 

# \## 5. Project Structure

# 

# ```text

# Smart-Transit/

# ├── booking-service/

# ├── validation-service/

# ├── db/

# ├── k8s/

# ├── docs/

# ├── Jenkinsfile

# ├── README.md

# └── .gitignore

# ```

# 

# \## 6. CI/CD Workflow

# 

# 1\. Developers push code to GitHub.

# 2\. Jenkins retrieves the source code.

# 3\. Jenkins builds the application and runs tests.

# 4\. Docker images are built and tagged.

# 5\. Images are published to Docker Hub.

# 6\. Kubernetes deploys the application.

# 

# \## 7. Team Organization

# 

# | Student | Responsibility |

# |---|---|

# | Student 1 | Application and API development |

# | Student 2 | Database and PostgreSQL |

# | Student 3 | Docker and Docker Compose |

# | Student 4 | GitHub, Jenkins and CI/CD |

# | Student 5 | Kubernetes and monitoring |

# 

# \## 8. Repository Branches

# 

# \- `main`: protected main branch.

# \- `dev`: development and integration branch.

# 

# Changes should be submitted through Pull Requests before merging into `main`.

# 

# \## 9. Project Status

# 

# Currently under development.

