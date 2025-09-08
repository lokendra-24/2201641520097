# 2201641520097 – Backend Test Submission

This repository contains my complete backend assignment solution for the Affordmed evaluation:

- **Logging Middleware** → A reusable Python module that sends structured logs to the `/logs` endpoint.
- **FastAPI URL Shortener** → A backend service that supports creating short URLs, redirecting, and fetching click statistics.

---

## 🚀 Tech Stack
- **Language**: Python 3.10+
- **Framework**: FastAPI
- **Logging**: Custom Python logger → Affordmed evaluation service
- **Storage**: In-memory (dictionary based)
- **Auth**: JWT access token (via `/register` & `/auth` APIs)
- **Tools**: Uvicorn, Pydantic, dotenv

---

## 📂 Project Structure

2201641520097/
├─ Logging Middleware/ # Python logger package
│ └─ pylogger/ # core logging code
│
├─ app/ # FastAPI backend service
│ ├─ core/ # Config & environment settings
│ ├─ services/ # Logger integration
│ ├─ storage/ # In-memory DB
│ ├─ models/ # Pydantic schemas
│ └─ main.py # FastAPI entrypoint
│
├─ scripts/ # Helper scripts (token generation, tests)
├─ requirements.txt
├─ .env.example # Template for environment variables
├─ .gitignore
└─ README.md


---


## ⚙️ Setup & Installation

### 1 Clone the repository
```bash
git clone https://github.com/<your-username>/2201641520097.git
cd 2201641520097
```

### 2  Create virtual environment & install dependencies
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1      # Windows PowerShell
pip install -r requirements.txt

```

### Environment Variables
```bash
LOGGER_BASE_URL=http://20.244.56.144/evaluation-service
LOGGER_CLIENT_ID=<from /register>
LOGGER_CLIENT_SECRET=<from /register>
LOGGER_ACCESS_TOKEN=<from /auth>
APP_HOST=127.0.0.1
APP_PORT=8000
URL_CODE_LENGTH=6
DEFAULT_VALIDITY_MINUTES=30

```

### ▶️ Run the Application
```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000


```
