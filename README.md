# Encyclopedia of Gojjam

A web-based knowledge management platform for documenting, collecting, reviewing, and preserving the history, culture, geography, people, and heritage of Gojjam, Ethiopia.

The **Encyclopedia of Gojjam** project aims to provide a collaborative digital environment where contributors, writers, reviewers, editors, and administrators can systematically collect and manage reliable knowledge about Gojjam.

The platform combines a React frontend, a Python/FastAPI backend, and MongoDB to support structured content collection, role-based workflows, user management, and editorial processes.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Objectives](#objectives)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Repository Structure](#repository-structure)
- [Prerequisites](#prerequisites)
- [Installation and Setup](#installation-and-setup)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Testing and Code Quality](#testing-and-code-quality)
- [API Documentation](#api-documentation)
- [User Roles and Permissions](#user-roles-and-permissions)
- [Application Workflows](#application-workflows)
- [Security Considerations](#security-considerations)
- [Future Work](#future-work)
- [Contributing](#contributing)
- [License](#license)

---

## Project Overview

Gojjam is a historically and culturally significant region of Ethiopia with a rich heritage, historical records, traditions, geographical characteristics, and notable personalities.

However, knowledge about the region is distributed across manuscripts, books, oral histories, institutional records, and individual collections.

The Encyclopedia of Gojjam project seeks to provide a structured digital platform for bringing this knowledge together.

The repository name, `gojjam-encyclopedia`, represents the project's objective: developing a collaborative encyclopedia dedicated to documenting and preserving the knowledge and heritage of Gojjam.

The application provides a foundation for managing the collection and editorial lifecycle of encyclopedia content.

## Objectives

The main objectives are to:

1. Digitally document and preserve the historical and cultural heritage of Gojjam.
2. Establish a collaborative platform for collecting and organizing encyclopedia knowledge.
3. Support structured keyword collection and approval.
4. Facilitate manuscript submission, review, and editorial management.
5. Implement role-based access control for different participants.
6. Provide a maintainable and extensible software architecture.
7. Establish a foundation for future online publication and public access to encyclopedia content.

---

## Key Features

### 1. User Authentication and Account Management

- User registration and login.
- JWT-based authentication.
- Secure password hashing using Argon2.
- Authenticated user profile retrieval.
- User profile management.
- Registered email addresses are read-only through ordinary profile updates.
- Password change functionality.
- Profile-picture upload, retrieval, replacement, and deletion.
- Role-based access control.

### 2. User Profile and Profile Pictures

Users can:

- View their registered email address.
- Update their full name.
- Update their institutional affiliation.
- Change their account password.
- Upload and replace profile pictures.
- Remove their profile pictures.

Profile pictures are stored using MongoDB GridFS.

Supported image formats:

- JPEG
- PNG
- WebP

The maximum profile-picture upload size is 2 MB.

### 3. Amharic Keyword Management

The keyword management module supports the collection and review of encyclopedia keywords.

Features include:

- Keyword submission.
- Keyword normalization.
- Duplicate detection.
- Preservation of original keyword spelling.
- Keyword approval and rejection.
- Review comments.
- Role-based keyword visibility and management.

Amharic normalization uses Unicode normalization and selected Ethiopic character equivalence mappings to improve duplicate detection.

### 4. Keyword Reservation

The reservation module allows manuscript writers to reserve approved keywords before preparing manuscripts.

Features include:

- Reserving approved keywords.
- Supporting multiple keyword reservations by a writer.
- Preventing duplicate reservations for the same keyword.
- Managing reservations through authenticated API endpoints.

### 5. Manuscript Management

The manuscript module provides the foundation for collecting encyclopedia articles.

Features include:

- Manuscript submission.
- Association of manuscripts with approved keywords.
- Manuscript title, abstract, and content management.
- Author association.
- Manuscript version tracking.
- Role-based manuscript access.

The module provides a foundation for subsequent editorial review and publication workflows.

### 6. Role-Based Access Control

The application defines distinct workflow roles to separate responsibilities across the encyclopedia development process.

Roles include:

- Administrator
- Keyword Collection Coordinator
- Keyword Collector
- Manuscript Writers Coordinator
- Manuscript Writer
- Field Specialist Coordinator
- Reviewer
- Chief Editor
- Associate Editor
- Content Editor
- Language Editor
- Technical Editor
- Advisory Board Member

Administrative role assignment is performed through a server-side administrative script rather than ordinary user profile updates.

### 7. Dashboard

The application includes a dashboard for accessing the available management functionality according to the authenticated user's role.

### 8. API and Database Management

- RESTful API architecture.
- MongoDB document storage.
- MongoDB indexes for important collections.
- MongoDB GridFS for profile-picture storage.
- Pydantic request and response validation.
- Centralized application configuration.

---

## Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| JavaScript (ES Modules) | Application programming language |
| React 19 | Component-based user interface |
| Vite 8 | Frontend development and build tooling |
| Redux Toolkit | Application state management |
| React Redux | React integration for Redux |
| React Router | Client-side routing |
| Axios | HTTP communication with the backend |
| CSS3 | Application styling |
| Oxlint | JavaScript/JSX linting |

### Backend

| Technology | Purpose |
|---|---|
| Python 3.11+ | Backend programming language |
| FastAPI | REST API framework |
| Pydantic | Data validation and schemas |
| PyMongo | MongoDB integration |
| MongoDB | Document-oriented database |
| MongoDB GridFS | File storage |
| Python-JOSE | JWT token handling |
| Passlib | Password hashing integration |
| Argon2 | Password hashing algorithm |
| Python-dotenv | Environment configuration |
| Python Multipart | Multipart file upload handling |
| Uvicorn | ASGI application server |

### Development and Testing

| Technology | Purpose |
|---|---|
| uv | Python dependency and environment management |
| pytest | Backend automated testing |
| HTTPX | HTTP testing client |
| Ruff | Python linting and code quality |
| npm | Frontend dependency management |
| Git | Version control |

---

## System Architecture

The application follows a client-server architecture.

```text
                 +--------------------------+
                 |       Web Browser        |
                 +------------+-------------+
                              |
                              |
                 +------------v-------------+
                 |     React Frontend       |
                 |                          |
                 | React Router             |
                 | Redux Toolkit            |
                 | Axios                    |
                 +------------+-------------+
                              |
                         HTTP / REST
                              |
                 +------------v-------------+
                 |      FastAPI Backend     |
                 |                          |
                 | Authentication           |
                 | Authorization            |
                 | Keyword Management       |
                 | Reservations             |
                 | Manuscript Management    |
                 | User Profile             |
                 +------------+-------------+
                              |
                              |
                 +------------v-------------+
                 |        MongoDB           |
                 |                          |
                 | Users                    |
                 | Keywords                 |
                 | Reservations             |
                 | Manuscripts              |
                 | Other application data   |
                 | GridFS file storage      |
                 +--------------------------+
```

The frontend communicates with the backend through REST API endpoints.

The backend validates requests, authenticates users, enforces authorization rules, and interacts with MongoDB.

---

## Repository Structure

```text
gojjam-encyclopedia/
│
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── roles.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   │
│   │   ├── routers/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── dashboard.py
│   │   │   ├── keywords.py
│   │   │   ├── manuscripts.py
│   │   │   ├── reservations.py
│   │   │   └── profile_picture.py
│   │   │
│   │   └── services/
│   │       ├── __init__.py
│   │       └── auth_service.py
│   │
│   ├── scripts/
│   │   └── promote_user.py
│   │
│   ├── tests/
│   │   ├── test_auth_password.py
│   │   ├── test_auth_profile.py
│   │   ├── test_keyword_api.py
│   │   ├── test_keyword_normalization.py
│   │   ├── test_manuscript_api.py
│   │   ├── test_profile_picture.py
│   │   └── test_reservation_api.py
│   │
│   ├── .env.example
│   ├── pyproject.toml
│   └── uv.lock
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   │   └── Navbar.jsx
│   │   ├── features/
│   │   │   └── authSlice.js
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx
│   │   │   ├── Home.jsx
│   │   │   ├── Keywords.jsx
│   │   │   ├── Login.jsx
│   │   │   ├── Manuscripts.jsx
│   │   │   ├── Profile.jsx
│   │   │   └── Register.jsx
│   │   ├── api.js
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   ├── main.jsx
│   │   └── store.js
│   │
│   ├── .env.example
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

### Backend directory

- `app/main.py`: FastAPI application initialization, middleware, router registration, database connectivity checks, and index initialization.
- `app/config.py`: Application configuration and environment-variable loading.
- `app/database.py`: MongoDB client, database collections, GridFS, and index creation.
- `app/roles.py`: Canonical application workflow roles.
- `app/schemas.py`: Pydantic data models and validation schemas.
- `app/security.py`: Authentication and password security utilities.
- `app/routers/`: REST API endpoint definitions.
- `app/services/`: Application business logic.
- `scripts/`: Administrative utilities.
- `tests/`: Backend automated tests.

### Frontend directory

- `src/components/`: Reusable user-interface components.
- `src/features/`: Redux application features and state management.
- `src/pages/`: Application pages.
- `src/api.js`: Axios API client configuration.
- `src/store.js`: Redux store configuration.
- `src/App.jsx`: Application routing and layout.
- `src/main.jsx`: Frontend entry point.

---

## Prerequisites

Install the following software before setting up the application:

| Software | Requirement |
|---|---|
| Git | Required |
| Python | 3.11 or later |
| uv | Current version |
| Node.js | Compatible with Vite 8 |
| npm | Compatible with installed Node.js |
| MongoDB | MongoDB Community Server or another accessible MongoDB deployment |

MongoDB must be running and accessible from the backend.

### Verify installations

```bash
git --version
python3 --version
uv --version
node --version
npm --version
mongosh --version
```

---

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/amare1990/gojjam-encyclopedia.git

cd gojjam-encyclopedia
```

### 2. Backend setup

Navigate to the backend directory:

```bash
cd backend
```

Install Python dependencies and development dependencies:

```bash
uv sync --dev
```

This creates the project virtual environment and installs the dependencies defined in `pyproject.toml` and `uv.lock`.

### 3. Backend environment configuration

Create the environment configuration file:

```bash
cp .env.example .env
```

Edit the file:

```bash
nano .env
```

Configure the appropriate MongoDB connection and application secrets.

See the [Configuration](#configuration) section for details.

### 4. Frontend setup

Open another terminal and navigate to the frontend directory:

```bash
cd gojjam-encyclopedia/frontend
```

Install the JavaScript dependencies:

```bash
npm ci
```

Create the frontend environment file:

```bash
cp .env.example .env
```

Configure the backend API URL:

```env
VITE_API_URL=http://localhost:8000/api
```

---

## Configuration

The application uses environment variables for backend and frontend configuration.

### Backend configuration

File: `backend/.env`

Example:

```env
MONGODB_URL=mongodb://localhost:27017
DATABASE_NAME=gojjam_encyclopedia

SECRET_KEY=replace-with-a-long-random-secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

CORS_ORIGINS=http://localhost:5173
```

| Variable | Description | Default |
|---|---|---|
| `MONGODB_URL` | MongoDB connection URL | `mongodb://localhost:27017` |
| `DATABASE_NAME` | MongoDB database name | `gojjam_encyclopedia` |
| `SECRET_KEY` | JWT signing secret | Development fallback |
| `ALGORITHM` | JWT signing algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | `60` |
| `CORS_ORIGINS` | Configured CORS origins | `http://localhost:5173` |

**Security warning:** Never use the development fallback secret in production. Generate a strong, random secret and store it securely.

The current application middleware explicitly allows the local frontend origins `localhost:5173` and `127.0.0.1:5173`. Production CORS configuration must be aligned with the deployed frontend domain.

### Frontend configuration

File: `frontend/.env`

```env
VITE_API_URL=http://localhost:8000/api
```

This specifies the base URL used by the frontend Axios client.

Environment files containing secrets or local configuration must not be committed to Git.

---

## Running the Application

The backend and frontend run as separate development processes.

### 1. Start MongoDB

Ensure the MongoDB service is running.

On Ubuntu:

```bash
sudo systemctl status mongod
```

If the service is installed but stopped:

```bash
sudo systemctl start mongod
```

### 2. Start the backend

From the `backend` directory:

```bash
uv run uvicorn app.main:app --reload
```

The backend will be available at:

```text
http://localhost:8000
```

Health endpoint:

```text
http://localhost:8000/health
```

### 3. Start the frontend

From the `frontend` directory:

```bash
npm run dev
```

The frontend will be available at:

```text
http://localhost:5173
```

Open the frontend address in your web browser.

---

## Testing and Code Quality

### Backend tests

From the `backend` directory:

Run the complete test suite:

```bash
uv run python -m pytest -q
```

Run a specific test module:

```bash
uv run python -m pytest tests/test_manuscript_api.py -q
```

Run Ruff:

```bash
uv run ruff check .
```

### Frontend linting

From the `frontend` directory:

```bash
npm run lint
```

### Frontend production build

```bash
npm run build
```

For a local preview of the production build:

```bash
npm run preview
```

### Verified development baseline

At the time of this documentation:

- Backend Ruff checks: passed.
- Backend automated tests: 92 passed.
- Frontend production build: successful.

---

## API Documentation

The backend uses FastAPI, which automatically generates interactive API documentation.

After starting the backend, access:

| Documentation | URL |
|---|---|
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| OpenAPI JSON | http://localhost:8000/openapi.json |

The API includes endpoints for authentication, dashboard functionality, keyword management, manuscript management, reservations, and profile-picture management.

---

## User Roles and Permissions

The platform uses role-based access control to separate responsibilities.

| Role | General responsibility |
|---|---|
| Administrator | Administrative user and system management |
| Keyword Collection Coordinator | Keyword collection oversight and review |
| Keyword Collector | Keyword submission |
| Manuscript Writers Coordinator | Coordination of manuscript writers |
| Manuscript Writer | Manuscript preparation and submission |
| Field Specialist Coordinator | Coordination of field specialists |
| Reviewer | Manuscript review |
| Chief Editor | Editorial leadership |
| Associate Editor | Editorial support |
| Content Editor | Content editing |
| Language Editor | Language editing |
| Technical Editor | Technical editing |
| Advisory Board Member | Advisory responsibilities |

Permissions are enforced by backend authorization logic rather than relying exclusively on frontend visibility.

Administrative role assignments are managed through the backend administrative script:

```text
backend/scripts/promote_user.py
```

Ordinary users cannot change their own workflow roles through profile management.

---

## Application Workflows

### Keyword collection workflow

1. A keyword collector submits a keyword.
2. The backend normalizes the keyword for comparison.
3. Duplicate keyword variants are checked.
4. The keyword is stored with a pending status.
5. The keyword collection coordinator reviews the submission.
6. The coordinator approves or rejects it.

Original keyword spelling is preserved while normalization supports more consistent duplicate detection.

### Keyword reservation workflow

1. A manuscript writer views approved keywords.
2. The writer selects a keyword to reserve.
3. The backend validates the reservation.
4. Multiple distinct keywords can be reserved by the same writer.
5. Duplicate reservations for the same keyword are rejected.

### Manuscript submission workflow

1. A manuscript writer selects an approved keyword.
2. The writer prepares the manuscript.
3. The writer provides the title, abstract, and content.
4. The backend validates the submission.
5. The manuscript is associated with its author and keyword.
6. The submitted manuscript is stored with version information.

---

## Security Considerations

The application incorporates several security mechanisms:

- JWT-based authentication.
- Argon2 password hashing.
- Backend-enforced role-based access control.
- Pydantic request validation.
- Restricted profile updates.
- Immutable registered email addresses through ordinary profile updates.
- Authenticated profile-picture operations.
- Profile-picture file type and size validation.
- Environment-based configuration.
- Git exclusion of environment files and generated artifacts.

Before production deployment, additional security hardening is required, including:

- Production secret management.
- HTTPS configuration.
- Production CORS configuration.
- Database access controls and credential management.
- Rate limiting and abuse protection.
- Security logging and monitoring.
- Backup and recovery procedures.
- Review of authentication token invalidation and expiration policies.

---

## Future Work

The current implementation provides a foundation for a larger collaborative encyclopedia platform.

Planned improvements include:

### 1. Editorial Workflow Expansion

- Complete manuscript review and revision workflows.
- Editorial assignment management.
- Review decisions and revision tracking.
- Content, language, and technical editing workflows.
- Editorial board and advisory board management.

### 2. Publication Management

- Encyclopedia volume management.
- Publication issue management.
- Final content approval.
- Public encyclopedia browsing and searching.
- Publication of approved manuscripts.

### 3. Infrastructure and Deployment

- Production deployment architecture.
- Containerization using Docker.
- CI/CD automation.
- Production database deployment.
- Automated database backups.
- Monitoring, logging, and alerting.
- Reverse proxy and HTTPS configuration.

### 4. Security and Reliability

- Improved authentication token lifecycle management.
- Enhanced authorization and security auditing.
- API rate limiting.
- Automated security testing.
- Improved error handling and observability.

### 5. Search and Discovery

- Full-text search.
- Advanced Amharic search and normalization.
- Search by historical period, geographical location, topic, and author.
- Improved content categorization and metadata management.

### 6. Public Access

- Public-facing encyclopedia pages.
- Mobile-friendly reading experience.
- Multilingual content support.
- Improved accessibility.

---

## Contributing

Contributions and suggestions are welcome.

A typical development workflow is:

1. Fork or clone the repository.
2. Create a feature branch.
3. Implement the required functionality.
4. Add or update automated tests.
5. Run backend linting and tests.
6. Run frontend linting and production build.
7. Commit the changes with a meaningful message.
8. Submit a pull request for review.

Example:

```bash
git checkout main
git pull origin main

git checkout -b feature/your-feature-name
```

Before submitting changes:

```bash
cd backend
uv run ruff check .
uv run python -m pytest -q

cd ../frontend
npm run lint
npm run build
```

---

## License

No license has currently been specified for this repository.

A license should be selected and added in a dedicated `LICENSE` file before the project is distributed under an explicit open-source license.

---

## Project Repository

GitHub:

https://github.com/amare1990/gojjam-encyclopedia

**Encyclopedia of Gojjam** — preserving and organizing the knowledge and heritage of Gojjam for present and future generations.