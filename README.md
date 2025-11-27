# SmartFin AI — Your Personal AI Financial Advisor

AI-powered financial insights, expense tracking, and smart planning in one secure application.

---

## Overview

SmartFin AI is a microservices-based personal finance platform that combines your real financial data with AI-driven advice to help you make better money decisions. Ask questions like "Should I invest or pay off debt?" and get personalized answers based on your actual income, expenses, and goals.

Built with FastAPI, PostgreSQL, Hugging Face LLMs, and Streamlit, this project demonstrates clean microservices architecture while solving real financial planning challenges.

---

## Features

- **AI Financial Chat** - Get personalized financial advice based on your real data
- **Expense Tracking** - Log expenses by category with visual analytics
- **Savings Goals** - Set targets and track progress with AI-calculated monthly contributions
- **Investment Tracker** - Monitor stocks, mutual funds, and crypto portfolio performance
- **Smart Budget Alerts** - Receive warnings before overspending
- **Secure Authentication** - JWT tokens with bcrypt password hashing
- **Chat History** - Review all past AI conversations and advice

---

## Tech Stack

```
Frontend     → Streamlit (localhost:8501)
Gateway      → FastAPI + JWT Auth (localhost:8000)
LLM Service  → FastAPI + Hugging Face (localhost:8001)
DB Service   → FastAPI + PostgreSQL (localhost:8002)
```

**Technologies**: FastAPI, PostgreSQL, Hugging Face, Streamlit, JWT, bcrypt

---

## Getting Started

### Prerequisites

- Python 3.11 or higher
- PostgreSQL
- Hugging Face account with API token

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/yourusername/smartfin-ai.git
cd smartfin-ai
```

**2. Set up PostgreSQL**

```sql
CREATE DATABASE smartfin_db;
```

**3. Install dependencies for each service**

```bash
# LLM Service
cd llm-service
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
deactivate
cd ..

# Database Service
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

**4. Configure environment variables**

Create `.env` files in each service directory:

**llm-service/.env**

```env
HUGGINGFACEHUB_API_TOKEN=hf_your_token_here
LLM_SERVICE_PORT=8001
```

**db-service/.env**

```env
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/smartfin_db
DB_SERVICE_PORT=8002
```

**gateway/.env**

```env
JWT_SECRET=your_generated_secret_key_here
JWT_ALGORITHM=HS256
GATEWAY_PORT=8000
LLM_SERVICE_URL=http://localhost:8001
DB_SERVICE_URL=http://localhost:8002
```

**frontend/.env**

```env
GATEWAY_URL=http://localhost:8000
```

Generate a JWT secret with: `openssl rand -hex 32`

**5. Run all services**

Open 4 terminal windows and run:

```bash
# Terminal 1: LLM Service
cd llm-service && source .venv/bin/activate
uvicorn app:app --port 8001 --reload
```

```bash
# Terminal 2: Database Service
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

Open http://localhost:8501 in your browser.

---

## Project Structure

```
smartfin-ai/
├── llm-service/      # AI advice generation
├── db-service/       # Database operations
├── gateway/          # Authentication and routing
├── frontend/         # Streamlit user interface
└── README.md
```

---

## API Documentation

Interactive API documentation available at: http://localhost:8000/docs

---

## Contributing

Contributions are welcome. Fork the repository, create a feature branch, make your changes, and submit a pull request.

Guidelines:

- Follow existing code style
- Write clear commit messages
- Test your changes thoroughly
- Update documentation as needed

---

## License

This project is licensed under the MIT License. See the LICENSE file for details.

---

## Acknowledgments

Built with FastAPI, Streamlit, Hugging Face, and PostgreSQL. Thanks to these amazing open-source communities for making this project possible.

---

## Contact

**Repository**: https://github.com/yourusername/smartfin-ai

**Issues**: Use GitHub Issues for bug reports and feature requests

---

SmartFin AI - Making financial planning accessible through AI-powered guidance.
