# Online Learning Platform — Backend API

A RESTful backend for an online learning platform, built with **FastAPI** and **SQLAlchemy**. The system provides course management, user authentication, role-based access, teacher and student features, and secure video streaming.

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

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| SQLAlchemy | ORM and database operations |
| MySQL / MariaDB | Relational database |
| PyMySQL | MySQL database driver |
| Pydantic | Data validation and serialization |
| Alembic | Database migrations |
| Uvicorn | ASGI application server |
| FFmpeg | Video processing and HLS conversion |
| HLS | Adaptive HTTP video streaming |
| AES-128 | HLS stream encryption |
| JWT | Authentication and authorization |

## 📁 Project Structure

```text
OnlineTeachingApi/
│
├── app/
│   ├── core/
│   │   ├── database.py
│   │   └── ...
│   │
│   ├── dependencies/
│   │   └── auth.py
│   │
│   ├── models/
│   │
│   ├── repositories/
│   │   └── base.py
│   │
│   ├── routers/
│   │
│   ├── Schema/
│   │
│   ├── service/
│   │
│   ├── main.py
│   └── ...
│
├── alembic/
├── storage/
│   ├── keys/
│   └── videos/
│
├── .env.example
├── requirements.txt
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/Abol447/backend-api.git
cd OnlineTeachingApi
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows:**
```powershell
venv\Scripts\activate
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install FFmpeg

FFmpeg must be installed and available in the system PATH.

Verify installation:

```bash
ffmpeg -version
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=mysql+pymysql://USERNAME:PASSWORD@localhost/online_teaching

SECRET_KEY=YOUR_SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

KEYS_DIR=storage/keys
VIDEOS_DIR=storage/videos

PUBLIC_API_URL=http://127.0.0.1:8000
FFMPEG_TIMEOUT=7200
```

**Important:** Never commit your actual `.env` file or production secrets to GitHub.

### 6. Run database migrations

```bash
alembic upgrade head
```

### 7. Start the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## 📚 API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: `/docs`
- ReDoc: `/redoc`

## 🔐 Video Security

The video streaming system uses HLS with AES-128 encryption.

Instead of exposing original MP4 files directly, videos are converted into encrypted HLS playlists and segments.

Protected resources include:

- HLS playlists (`.m3u8`)
- Encryption keys (`.key`)
- Video segments (`.ts`)

Each streaming request is subject to authentication and course-access validation.

**Security note:** AES-128 HLS encryption is not equivalent to DRM. It protects video delivery but cannot completely prevent authorized users from recording or reconstructing streamed content.

## 🔧 Development

The project follows a layered architecture to separate responsibilities:

- **Routers:** Handle HTTP requests and responses.
- **Services:** Implement application and business logic.
- **Repositories:** Handle database operations.
- **Models:** Define database entities.
- **Schemas:** Validate and serialize API data.
- **Dependencies:** Provide shared authentication and application dependencies.

## 📌 Future Improvements

- Automated testing and API integration tests
- Improved video delivery and streaming performance
- Rate limiting for protected endpoints
- Better logging and monitoring
- Docker-based deployment
- More advanced video access protection


