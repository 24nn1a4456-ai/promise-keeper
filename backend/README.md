# PromiseKeeper AI — Backend

AI-powered customer support platform with customer memory and commitment verification.

## Tech Stack
- Python 3.13
- FastAPI
- SQLite
- SQLAlchemy
- Hindsight AI (customer memory)
- Groq API (AI response generation)

## Project Structure

```text
backend/
├── app/
│   ├── routes/
│   ├── services/
│   ├── __init__.py
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   └── schemas.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

### 1. Create a virtual environment

```powershell
python -m venv .venv
```

### 2. Activate it

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and add your own API credentials.

Never share your actual `.env` file.

### 5. Start the backend

```powershell
python -m uvicorn app.main:app --reload
```

## API Documentation

After starting the server, open:

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI JSON: http://127.0.0.1:8000/openapi.json
- Health check: http://127.0.0.1:8000/health

## Main API Modules

- Customers
- Orders
- Refunds
- Tickets
- Commitments
- Resolutions
- Audit Trail
- AI Support

## AI and Memory

- Groq generates customer support responses.
- Hindsight stores and retrieves customer-specific historical memories.
- SQLite remains the authoritative database for business records and commitment verification.

## Security Note

Authentication and authorization must be configured before production deployment. Keep API keys private and do not commit `.env`.