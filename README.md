# SmartFin AI — Your Personal AI Financial Advisor

_AI-powered financial insights, expense tracking, and smart planning — all in one secure app._

---

**SmartFin AI** is a **microservices-based personal finance platform** that combines **your real data** with **AI-driven advice** to help you make better money decisions.

Built with **FastAPI**, **PostgreSQL**, **Hugging Face LLMs**, and **Streamlit**, this project is both a **working financial tool** and a **real-world example** of clean microservices architecture.

---

## Features

| Feature                 | What It Does                                                                                       |
| ----------------------- | -------------------------------------------------------------------------------------------------- |
| **AI Financial Chat**   | Ask _"Should I invest or pay off debt?"_ — get answers based on _your_ income, expenses, and goals |
| **Expense Tracking**    | Log spends by category, view charts, and get AI tips on cutting costs                              |
| **Savings Goals**       | Set a target (vacation, car, house) — AI calculates monthly savings needed                         |
| **Investment Tracker**  | Log stocks, mutual funds, crypto — track growth over time                                          |
| **Smart Budget Alerts** | Get warned when you're close to overspending                                                       |
| **Secure Login**        | JWT tokens + bcrypt password hashing                                                               |
| **Chat History**        | Every AI conversation is saved — review advice anytime                                             |

---

## Screenshots

<div align="center">

### Dashboard Overview

![Dashboard](screenshots/dashboard.png)

---

### AI Advisor in Action

![AI Chat](screenshots/ai-chat.png)

---

### Expense Breakdown

![Expenses](screenshots/expenses.png)

---

### Goal Progress Tracker

![Goals](screenshots/goals.png)

</div>

---

## Tech Stack (Microservices)

```
Frontend     → Streamlit (localhost:8501)
Gateway      → FastAPI + JWT Auth (localhost:8000)
LLM Service  → FastAPI + Hugging Face (localhost:8001)
DB Service   → FastAPI + SQLAlchemy + PostgreSQL (localhost:8002)
```

- **FastAPI** – Fast, auto-documented APIs
- **PostgreSQL** – Reliable, production-ready database
- **Hugging Face** – Open LLMs (`mistral`, `llama3`, etc.)
- **JWT + bcrypt** – Secure authentication
- **Streamlit** – Beautiful, interactive UI in minutes
- **Virtual Environments** – Clean, isolated dependencies per service

---

## Getting Started

### Prerequisites

- Python 3.11 or higher
- PostgreSQL (local installation)
- [Hugging Face Account](https://huggingface.co) – get a **free API token**

---

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/smartfin-ai.git
cd smartfin-ai
```

---

### 2. Set Up PostgreSQL

Open `psql` or use your GUI tool:

```sql
CREATE DATABASE smartfin_db;
```

> Default user: `postgres`, password: `postgres` (or update in `.env`)

---

### 3. Environment Variables

Create `.env` files in each service:

```bash
cp */.env.example */.env
```

#### `llm-service/.env`

```env
HUGGINGFACEHUB_API_TOKEN=hf_XXXXXXXXXXXXXXXXXXXXXXXXXXXX
LLM_SERVICE_PORT=8001
```

#### `db-service/.env`

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/smartfin_db
DB_SERVICE_PORT=8002
```

#### `gateway/.env`

```env
JWT_SECRET=your_very_long_random_secret_key_here_32_chars_min
JWT_ALGORITHM=HS256
GATEWAY_PORT=8000
LLM_SERVICE_URL=http://localhost:8001
DB_SERVICE_URL=http://localhost:8002
```

#### `frontend/.env`

```env
GATEWAY_URL=http://localhost:8000
```

> **Generate a strong JWT secret**:
>
> ```bash
> openssl rand -hex 32
> ```

---

### 4. Set Up Virtual Environments & Install Dependencies

Each service has its own isolated environment:

```bash
# LLM Service
cd llm-service
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
deactivate
cd ..

# DB Service
cd db-service
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
deactivate
cd ..

# Gateway
cd gateway
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
deactivate
cd ..

# Frontend
cd frontend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
deactivate
cd ..
```

---

### 5. Run All Services (4 Terminals)

Open **4 terminal windows** and run:

```bash
# Terminal 1: LLM Service
cd llm-service && source .venv/bin/activate
uvicorn app:app --port 8001 --reload
```

```bash
# Terminal 2: DB Service
cd db-service && source .venv/bin/activate
uvicorn app:app --port 8002 --reload
```

```bash
# Terminal 3: Gateway
cd gateway && source .venv/bin/activate
uvicorn app:app --port 8000 --reload
```

```bash
# Terminal 4: Frontend
cd frontend && source .venv/bin/activate
streamlit run app.py --server.port 8501
```

**Open in browser**: [http://localhost:8501](http://localhost:8501)

---

## API Documentation

After starting the gateway:  
[http://localhost:8000/docs](http://localhost:8000/docs) – Interactive Swagger UI

### Example: Register a User

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alex",
    "email": "alex@smartfin.com",
    "password": "SecurePass123",
    "income": 80000,
    "expenses": 45000
  }'
```

---

## Project Structure

```
smartfin-ai/
├── llm-service/      # AI advice generation
├── db-service/       # Database operations (CRUD)
├── gateway/          # Authentication & request routing
├── frontend/         # Streamlit user interface
├── screenshots/      # Images for README
└── README.md
```

---

## Troubleshooting

| Problem                   | Solution                                               |
| ------------------------- | ------------------------------------------------------ |
| `Connection refused` (DB) | Ensure PostgreSQL is running and `.env` URL is correct |
| `401 Unauthorized`        | Log in again — JWT may have expired                    |
| AI response slow          | Free Hugging Face tier — responses take 5–10 seconds   |
| Streamlit CORS warning    | Keep `enableCORS = true` in `.streamlit/config.toml`   |

---

## `.streamlit/config.toml` (Recommended)

Create this file in your home folder or project root:

```toml
[server]
enableCORS = true
enableXsrfProtection = true
port = 8501
```

---

## Built With

- **FastAPI** – The engine behind every service
- **Streamlit** – For fast, beautiful dashboards
- **Hugging Face** – Powered by open-source LLMs
- **PostgreSQL** – Rock-solid data storage
- **Virtual Environments** – Clean, reproducible setup

---

> **SmartFin AI** is more than code — it's a tool to help people take control of their finances with clarity and confidence.

---

**Star this project if you found it useful!**

---

```

---

### Final Steps

1. **Create `screenshots/` folder**
2. **Add your 5 images**:
   - `banner.png`
   - `dashboard.png`
   - `ai-chat.png`
   - `expenses.png`
   - `goals.png`
3. **Create `README.md` → paste this entire file**
4. **Commit & push**


---

```
