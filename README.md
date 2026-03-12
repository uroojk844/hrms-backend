# HRMS Lite - Backend

A lightweight, robust FastAPI backend for the Human Resource Management System (HRMS) Lite application. It provides RESTful APIs for managing employees and handling daily attendance records.

## 🚀 Features
- **Employee Management**: CRUD operations for personnel data.
- **Attendance Tracking**: Specialized endpoints for daily marking, including date-range filtering and per-employee summaries.
- **Upsert Logic**: Intelligent attendance marking that prevents duplicates.
- **Automatic Documentation**: Built-in Swagger UI and Redoc.

## 🛠 Tech Stack
- **Framework**: [FastAPI](https://fastapi.tiangolo.com/) (Python 3.9+)
- **ORM**: [SQLAlchemy](https://www.sqlalchemy.org/)
- **Database**: SQLite (local development)
- **Validation**: [Pydantic v2](https://docs.pydantic.dev/)
- **Server**: Uvicorn

## 💻 Local Setup

### 1. Prerequisite
Ensure you have **Python 3.9+** installed.

### 2. Clone and Navigate
```powershell
cd backend
```

### 3. Setup Virtual Environment
```powershell
# Create venv
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Mac/Linux)
source venv/bin/activate
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 5. Run the Server
```powershell
uvicorn main:app --reload
```
The API will be available at `http://localhost:8000`.
- **Interactive Docs**: `http://localhost:8000/docs`

## 🌐 Deployment (Render)
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Environment Variables**: Set `PYTHON_VERSION` to `3.11.8`.
