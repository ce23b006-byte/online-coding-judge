# Online Coding Judge Platform

A small LeetCode-style coding platform built for learning backend and SDE concepts.

## Stack
- Frontend: React + TypeScript + Vite
- Backend: FastAPI + SQLAlchemy
- Database: PostgreSQL
- Authentication: JWT
- Code execution: Docker
- Testing: Pytest

## Features
- Register/login
- Browse coding problems
- Submit Python or C++ solutions
- Execute submissions against test cases inside isolated Docker containers
- Submission history
- Simple admin endpoint for creating problems

## Run

### 1. Start PostgreSQL
```bash
docker compose up -d db
```

### 2. Start the API
```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000.

### 3. Start the frontend
```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite.

### Important
The submission runner requires Docker to be installed and running. Do not expose this development judge directly to the public internet. Arbitrary code execution is security-sensitive; production systems need stronger sandboxing, quotas, worker isolation, monitoring, and authentication.
