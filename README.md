
# Online Learning Platform — Backend API

A RESTful backend for an online learning platform, built with **FastAPI** and **SQLAlchemy**. The system provides course management, user authentication, role-based access, teacher and student features, and secure video streaming.

The application is containerized using **Docker and Docker Compose**, providing a consistent development environment and simplifying deployment.

## 🚀 Features

### Authentication & Authorization

- User registration and login
- JWT-based authentication
- Access and refresh token support
- Role-based access control
- Password management

### Course Management

- Create, update, delete, and retrieve courses
- Course publishing and status management
- Course categories and sections
- Lesson management
- Course access control

### Student Features

- Browse available courses
- Access enrolled courses
- Wishlist management
- View course lessons and sections

### Teacher Features

- Teacher profiles
- Teacher course management
- Course and lesson management
- Teacher dashboard endpoints

### Secure Video Streaming

- Video upload and background processing
- MP4 to HLS conversion using FFmpeg
- AES-128 encryption for HLS streams
- Protected playlists, encryption keys, and video segments
- Authorization and course-access validation for streaming requests

### Docker Integration

- Containerized backend application
- MySQL database container
- phpMyAdmin database management
- Automatic FFmpeg installation
- Persistent database storage
- Persistent video and file storage
- Automatic code synchronization
- Hot reload for development
- Internal Docker networking

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Backend programming language |
| FastAPI | REST API framework |
| SQLAlchemy | ORM and database operations |
| MySQL 8.4 | Relational database |
| PyMySQL | MySQL database driver |
| Pydantic | Data validation and serialization |
| Alembic | Database migrations |
| Uvicorn | ASGI application server |
| FFmpeg | Video processing and HLS conversion |
| HLS | HTTP video streaming |
| AES-128 | HLS stream encryption |
| JWT | Authentication and authorization |
| Docker | Application containerization |
| Docker Compose | Multi-container orchestration |
| phpMyAdmin | Database administration |
| Git / GitHub | Version control |

## 🏗️ Docker Architecture

The application consists of three Docker services:

| Service | Description | Port |
|---|---|---|
| api | FastAPI backend with Python and FFmpeg | 8000 |
| db | MySQL 8.4 database | 3306 (internal) |
| phpmyadmin | Web-based database management | 8080 |

All services communicate through an internal Docker network.

```mermaid
flowchart TD
    Client[Client / Frontend]
    Developer[Developer]
    API[FastAPI Container]
    PMA[phpMyAdmin Container]
    DB[MySQL Container]
    Volume[(MySQL Volume)]
    Storage[(Video and File Storage)]

    Client -->|Port 8000| API
    Developer -->|Port 8080| PMA
    Developer -->|Source Code / Hot Reload| API
    API -->|db:3306| DB
    PMA -->|db:3306| DB
    DB --> Volume
    API --> Storage
```

## 📁 Project Structure

```text
OnlineTeachingApi/
│
├── app/
│   ├── core/
│   │   ├── database.py
│   │   └── ...
│   ├── dependencies/
│   │   └── auth.py
│   ├── models/
│   ├── repositories/
│   │   └── base.py
│   ├── routers/
│   ├── Schema/
│   ├── service/
│   └── main.py
│
├── alembic/
├── static/
│   └── uploads/
│
├── storage/
│   ├── raw_videos/
│   ├── videos/
│   └── keys/
│
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── .gitignore
├── .env.example
├── alembic.ini
├── requirements.txt
└── README.md
```

## ⚙️ Getting Started with Docker

### Prerequisites

Make sure the following tools are installed:

- Git
- Docker Engine or Docker Desktop
- Docker Compose V2

Verify your installation:

```bash
git --version
docker --version
docker compose version
```

Python, MySQL, FFmpeg, and phpMyAdmin do not need to be installed separately on the host machine.

### 1. Clone the repository

```bash
git clone https://github.com/Abol447/backend-api.git
cd backend-api
```

### 2. Configure environment variables

Create a `.env` file using `.env.example`.

**Windows PowerShell:**

```powershell
Copy-Item .env.example .env
```

**Linux / macOS:**

```bash
cp .env.example .env
```

Configure the environment variables:

```env
# MySQL Configuration

MYSQL_DATABASE=online_teaching
MYSQL_USER=teaching
MYSQL_PASSWORD=change_me
MYSQL_ROOT_PASSWORD=change_root_password

# Database Connection

DATABASE_URL=mysql+pymysql://teaching:change_me@db:3306/online_teaching

# Authentication

SECRET_KEY=replace_with_a_secure_random_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Video Storage

KEYS_DIR=storage/keys
VIDEOS_DIR=storage/videos

# Application Configuration

PUBLIC_API_URL=http://localhost:8000
FFMPEG_TIMEOUT=7200
```

Replace the example passwords and secret key before starting the application.

Docker Compose configures the backend database connection using the internal MySQL service hostname `db`.

**Important:** Never commit your actual `.env` file, database passwords, JWT secrets, or encryption keys to GitHub.

### 3. Build and start the containers

```bash
docker compose up -d --build
```

Docker will automatically:

- Download the required base images
- Install Python dependencies
- Install FFmpeg
- Build the backend image
- Create the MySQL container
- Create the phpMyAdmin container
- Create the internal Docker network
- Initialize persistent storage

The initial build may take several minutes.

### 4. Check container status

```bash
docker compose ps
```

The following services should be running:

```text
api
db
phpmyadmin
```

### 5. Run database migrations

```bash
docker compose exec api alembic upgrade head
```

This applies the database migrations to the MySQL database.

If the backend cannot start before the database schema is initialized, run migrations using a temporary container:

```bash
docker compose run --rm api alembic upgrade head
```

Then restart the backend:

```bash
docker compose up -d api
```

### 6. Access the application

| Service | URL |
|---|---|
| Backend API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| ReDoc | http://localhost:8000/redoc |
| phpMyAdmin | http://localhost:8080 |

## 🗄️ Database Management

### Using phpMyAdmin

Open:

```text
http://localhost:8080
```

Log in using the credentials configured in your `.env` file.

| Field | Value |
|---|---|
| Server | db |
| Username | MYSQL_USER |
| Password | MYSQL_PASSWORD |
| Database | MYSQL_DATABASE |

The root account can also be used for administrative operations.

### Using the MySQL CLI

```bash
docker compose exec db mysql -u root -p
```

Select the database:

```sql
USE online_teaching;
SHOW TABLES;
```

## 💾 Persistent Storage

The project uses Docker named volumes and bind mounts to preserve application data.

| Storage | Container Path | Purpose |
|---|---|---|
| mysql_data | /var/lib/mysql | MySQL database files |
| ./static/uploads | /app/static/uploads | Uploaded files |
| ./storage/raw_videos | /app/storage/raw_videos | Original videos |
| ./storage/videos | /app/storage/videos | Processed HLS videos |
| ./storage/keys | /app/storage/keys | Encryption keys |

Database records and uploaded files are preserved when containers are restarted or recreated.

Stopping or removing containers does not normally delete persistent data.

**Warning:** Running `docker compose down -v` removes the named database volume and may permanently delete database records.

## 🔧 Development with Docker

The backend supports live source code synchronization using Docker bind mounts and Uvicorn hot reload.

The local application directory is mounted inside the backend container:

```yaml
volumes:
  - ./app:/app/app
```

Uvicorn runs with the following development command:

```yaml
command: >
  uvicorn app.main:app
  --host 0.0.0.0
  --port 8000
  --proxy-headers
  --reload
```

Changes made to Python files inside the local `app/` directory are automatically synchronized with the container.

There is no need to rebuild the Docker image after ordinary Python code changes.

### View live backend logs

```bash
docker compose logs -f api
```

### Rebuild the backend

Rebuild the image when modifying:

- requirements.txt
- Dockerfile
- Python dependencies
- System packages

```bash
docker compose up -d --build api
```

### Apply Docker Compose configuration changes

```bash
docker compose up -d
```

### Restart the backend

```bash
docker compose restart api
```

### Access the backend container

```bash
docker compose exec api bash
```

### Verify FFmpeg installation

```bash
docker compose exec api ffmpeg -version
```

### Verify Python version

```bash
docker compose exec api python --version
```

## 🔄 Updating the Project

To download the latest source code from GitHub:

```bash
git pull
```

Changes inside the mounted `app/` directory are automatically applied through hot reload.

If dependencies or the Dockerfile have changed:

```bash
docker compose up -d --build api
```

If database migrations have been added:

```bash
docker compose exec api alembic upgrade head
```

## 📦 Docker Commands

| Command | Description |
|---|---|
| `docker compose up -d` | Start all services |
| `docker compose up -d --build` | Build and start services |
| `docker compose ps` | View running services |
| `docker compose ps -a` | View all service containers |
| `docker compose stop` | Stop services |
| `docker compose start` | Start stopped services |
| `docker compose restart api` | Restart the backend |
| `docker compose down` | Remove containers and network |
| `docker compose logs -f api` | View backend logs |
| `docker compose logs -f db` | View database logs |
| `docker compose exec api bash` | Access backend shell |
| `docker images` | List Docker images |
| `docker volume ls` | List Docker volumes |

## 💾 Database Backup and Restore

### Create a backup

```bash
docker compose exec db sh -c 'mysqldump -u root -p"$MYSQL_ROOT_PASSWORD" --databases "$MYSQL_DATABASE" > /tmp/backup.sql'
```

Copy the backup to the host machine:

```bash
docker compose cp db:/tmp/backup.sql ./backup.sql
```

### Restore a backup

Copy the backup into the database container:

```bash
docker compose cp ./backup.sql db:/tmp/backup.sql
```

Restore the database:

```bash
docker compose exec db sh -c 'mysql -u root -p"$MYSQL_ROOT_PASSWORD" < /tmp/backup.sql'
```

Restoring a backup is recommended on an empty database or after backing up existing data.

Database backups may contain sensitive information and must not be committed to public repositories.

## 📚 API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🔐 Video Security

The video streaming system uses HLS with AES-128 encryption.

Instead of exposing original MP4 files directly, videos are converted into encrypted HLS playlists and segments.

Protected resources include:

- HLS playlists (`.m3u8`)
- Encryption keys (`.key`)
- Video segments (`.ts`)

Streaming requests are subject to authentication and course-access validation.

Encryption keys and processed videos are stored in persistent directories outside the container's writable layer.

**Security note:** AES-128 HLS encryption is not equivalent to DRM. It protects video delivery but cannot completely prevent authorized users from recording or reconstructing streamed content.

## 🧩 Application Architecture

The project follows a layered architecture to separate responsibilities:

- **Routers:** Handle HTTP requests and responses.
- **Services:** Implement application and business logic.
- **Repositories:** Handle database operations.
- **Models:** Define database entities.
- **Schemas:** Validate and serialize API data.
- **Dependencies:** Provide shared authentication and application dependencies.

```mermaid
flowchart TD
    Client[Client]
    Router[Routers]
    Service[Services]
    Repository[Repositories]
    ORM[SQLAlchemy Models]
    DB[(MySQL)]

    Client --> Router
    Router --> Service
    Service --> Repository
    Repository --> ORM
    ORM --> DB
```

## 🚢 Production Deployment

The current Docker Compose configuration is intended for local development.

Before deploying to production:

- Disable Uvicorn hot reload
- Remove the source code bind mount
- Configure strong database passwords
- Generate a secure JWT secret
- Configure HTTPS
- Use a reverse proxy such as Nginx
- Restrict phpMyAdmin access or disable it
- Configure regular database and storage backups
- Configure application logging and monitoring
- Use versioned Docker images
- Configure trusted proxy settings

## ⚠️ Troubleshooting

### Backend container keeps restarting

Check the backend logs:

```bash
docker compose logs --tail=100 api
```

Test application imports:

```bash
docker compose run --rm --no-deps api python -c "import app.main"
```

### Database connection fails

Check the database container:

```bash
docker compose ps
docker compose logs --tail=100 db
```

Make sure the backend uses `db` instead of `localhost` as the database hostname inside Docker.

### Missing environment variables

Make sure the `.env` file exists in the project root.

Validate the Docker Compose configuration:

```bash
docker compose config --quiet
```

### Code changes are not applied

Check that the source code bind mount and Uvicorn reload option are configured.

Recreate the backend container if necessary:

```bash
docker compose up -d --force-recreate api
```

## 📌 Future Improvements

- Expanded automated testing and API integration tests
- GitHub Actions CI/CD pipeline
- Docker image publishing to a container registry
- Automated production deployment
- Improved video delivery and streaming performance
- Rate limiting for protected endpoints
- Background task queue for video processing
- Centralized logging and monitoring
- Automated database backups
- More advanced video access protection
