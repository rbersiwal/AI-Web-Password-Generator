# KeyNest — AI-Powered Web Password Generator

A portfolio-ready password generator with a Flask web application, a standalone Go password-generation microservice, optional OpenAI memorable-password generation, user authentication, encrypted password storage, automated tests, and GitHub Actions CI.

## Features
- Cryptographically secure random passwords (Python `secrets`; Go service uses `crypto/rand`).
- Configurable length (8–64) and character groups.
- Memorable passphrase-style passwords; uses OpenAI when configured and safely falls back to a local word generator.
- Account registration/login with Werkzeug password hashing and Flask sessions.
- Saved passwords encrypted at rest using Fernet.
- SQLite by default; optional MySQL connection.
- Pytest suite using isolated temporary SQLite databases and no live AI calls.
- GitHub Actions test/lint/security-scan workflow.

## Important architecture note
The Flask app currently serves the frontend and Python generation API. The Go service is included as a separate, runnable microservice with its own `/generate` endpoint. This keeps the project easy to run locally while demonstrating both implementations. To route Flask generation requests through Go, integrate an HTTP client call to `GO_SERVICE_URL` in `backend/app.py` (the current Flask endpoint uses Python's `secrets` implementation).

## Requirements
- Python 3.10+
- Go 1.22+ (for the Go microservice)
- MySQL 8+ only if using MySQL; otherwise SQLite is built in.

## Run locally (Windows PowerShell)

From the project root:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
Copy-Item backend\.env.example backend\.env
```

Generate a Fernet key and copy it into `backend/.env`:
```powershell
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```
Also replace `SECRET_KEY` with a long random value. Set `OPENAI_API_KEY` only if you want OpenAI-powered memorable passwords.

Load environment variables and start Flask:
```powershell
pip install python-dotenv
python -c "from dotenv import load_dotenv; load_dotenv('backend/.env')"
```
The command above only loads variables for that process, so the simplest reliable option is to run Flask with dotenv:
```powershell
pip install python-dotenv
python -m flask --app backend.app run --debug
```
Flask does not automatically load `backend/.env` from this layout. For a dependable setup, create a `.env` file in the project root (copy `backend/.env.example` to `.env`) and run:
```powershell
python run.py
```
Open http://127.0.0.1:5000.

### Start the Go service (separate terminal)
```powershell
cd go-service
go run .
```
Health check: http://127.0.0.1:8081/health. Generate endpoint: `POST http://127.0.0.1:8081/generate`.

## Run tests
From the project root:
```powershell
python -m pytest -q
```
Tests use temporary SQLite files and mock/avoid external AI calls.

## MySQL (optional)
Create a database named `password_generator`, then set in `.env`:
```text
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/password_generator
```
Use URL-encoded special characters in credentials. SQLite is the default for quick local setup.

## API
- `GET /api/health`
- `POST /api/register` — `{ "username": "alice", "password": "at-least-8-chars" }`
- `POST /api/login`
- `POST /api/logout`
- `GET /api/me`
- `POST /api/generate` — `{ "length": 20, "uppercase": true, "lowercase": true, "numbers": true, "symbols": true }`
- `POST /api/generate/memorable` — `{ "preferences": "space and nature" }`
- `GET /api/passwords` (authenticated)
- `POST /api/passwords` (authenticated) — `{ "label": "Email", "password": "..." }`
- `DELETE /api/passwords/<id>` (authenticated)

## Security notes before production
This is a learning/portfolio project, not a production password manager. Add HTTPS, CSRF protection, rate limiting, secure cookie settings, secret management, database migrations, key rotation, audit logging, and a dedicated secrets-management service before production. Never commit `.env` or real passwords. A server-side decrypt-and-return vault has a different threat model from a zero-knowledge password manager.
