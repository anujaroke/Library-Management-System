# Library Management System

A simple yet powerful Library Management System built with **FastAPI** (Backend) and **Vanilla JavaScript** (Frontend), using **MySQL** as the database.

## Features

- **User Authentication**: Register and Login (JWT-based).
- **Book Management**: Add, View, and Delete books.
- **Member Management**: Add, View, and Delete members.
- **Smart Transactions**: Issue and Return books with automatic stock updates.
- **Duplicate Handling**: 
    - Auto-increments book copies if duplicate titles are added.
    - Prevents registering duplicate member emails.
- **Search**: Real-time search for books by title or author.

## Tech Stack

- **Backend**: Python 3.14, FastAPI, Uvicorn
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, JavaScript (Fetch API)

## Prerequisites

- Python 3.8+
- MySQL Server installed and running

## Setup Instructions

### 1. Database Configuration

1. Make sure your MySQL server is running.
2. Create a database named `library_db` (or as configured in `.env`).
3. Update the `app/core/config.py` file or create a `.env` file with your database credentials:

```python
DB_HOST = "localhost"
DB_USER = "root"
DB_PASS = "your_password"
DB_NAME = "library_db"
```

### 2. Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Library-Management
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Mac/Linux
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### 3. Initialize Database

Run the setup script to create tables and seed initial data:
```bash
python setup_db.py
```

### 4. Run the Application

Start the FastAPI server:
```bash
uvicorn app.main:app --reload
```

The application will be available at: `http://127.0.0.1:8000`

## API Documentation

FastAPI provides automatic interactive documentation. Once the server is running, visit:
- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`
