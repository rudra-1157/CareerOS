# CareerOS — Production Deployment Guide

This guide outlines the production deployment architectures for CareerOS, including containerized Docker Compose setups, standalone Linux VPS deployments, and cloud-hosted environments.

---

## 1. 🐳 One-Command Deployment with Docker Compose (Recommended)

CareerOS includes ready-to-run container configurations for both the FastAPI backend and the Vite + React frontend (powered by Nginx).

### Prerequisites
- [Docker Engine](https://docs.docker.com/engine/install/) (>= 24.0)
- [Docker Compose](https://docs.docker.com/compose/) (>= 2.20)

### Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/your-org/CareerOS.git
cd CareerOS

# 2. Configure environment variables
cp .env.example .env
# Edit .env and supply your GEMINI_API_KEY and SECRET_KEY

# 3. Launch platform containers
docker compose up -d --build
```

### Verified Service Ports
- **Frontend App**: [http://localhost](http://localhost) (or port 80 / 5173)
- **Backend API**: [http://localhost:8000/api/v1](http://localhost:8000/api/v1)
- **Swagger Documentation**: [http://localhost:8000/docs](http://localhost:8000/docs)

---

## 2. 🚀 Manual Bare-Metal / VPS Deployment

### A. Backend (Systemd + Gunicorn/Uvicorn)

1. **Python Environment Setup**:
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

2. **Systemd Service Unit** (`/etc/systemd/system/careeros-backend.service`):
   ```ini
   [Unit]
   Description=CareerOS FastAPI Application
   After=network.target

   [Service]
   User=www-data
   Group=www-data
   WorkingDirectory=/var/www/careeros/backend
   Environment="PATH=/var/www/careeros/backend/venv/bin"
   ExecStart=/var/www/careeros/backend/venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 --workers 4

   [Install]
   WantedBy=multi-user.target
   ```

3. **Enable & Start Backend**:
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable careeros-backend
   sudo systemctl start careeros-backend
   ```

### B. Frontend (Nginx Production Reverse Proxy)

1. **Compile Static Distribution**:
   ```bash
   cd frontend
   npm ci
   npm run build
   # Compiled assets will be output to frontend/dist
   ```

2. **Deploy via Nginx**:
   Copy `frontend/nginx.conf` into `/etc/nginx/sites-available/careeros` and point `root` to `/var/www/careeros/frontend/dist`.

---

## 3. 🔐 Environment Variables Reference

| Variable | Description | Default | Production Value |
| :--- | :--- | :--- | :--- |
| `PROJECT_NAME` | Display name of the platform | `"CareerOS Backend"` | `"CareerOS Production"` |
| `DATABASE_URL` | Database connection string | `sqlite:///./careeros.db` | `postgresql+psycopg2://user:pass@host:5432/careeros` |
| `SECRET_KEY` | JWT signing secret key | *(dev key)* | Strong random 256-bit string |
| `GEMINI_API_KEY` | Google Gemini AI LLM key | *(empty / demo key)* | Valid API key from Google AI Studio |
| `ALLOWED_ORIGINS` | CORS allowed origins | `["http://localhost:5173", "*"]` | `["https://careeros.yourdomain.com"]` |

---

## 4. 🧪 Pre-Flight Smoke Test Suite

To verify full system operation post-deployment:

```bash
# 1. Health check
curl -f http://localhost:8000/docs

# 2. Check Demo User Accounts
curl -s http://localhost:8000/api/v1/auth/demo-users

# 3. Authenticate Student Demo
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"student@careeros.edu","password":"password123"}'
```

