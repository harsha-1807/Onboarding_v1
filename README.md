# Team Onboarding & Access Agent

A full-stack hackathon project that automates employee lifecycle management (hire → onboard → offboard) across GitHub, Slack, Notion, and Email using role-based access control.

## Stack
- **Backend**: 
FastAPI + SQLite + SQLAlchemy
- **Frontend**: React + Vite + Tailwind CSS
- **Agent Logic**: Custom state machine with regex intent parsing

## Quick Start

### 1. Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Copy env and fill in your API keys
copy ..\\.env.example .env

# Run server
uvicorn app.main:app --reload --port 8000
```

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open **http://localhost:5173** for the Admin Console.

---

## Environment Variables

Copy `.env.example` to `backend/.env` and configure:

| Variable | Description |
|----------|-------------|
| `GITHUB_TOKEN` | GitHub classic token (repo, admin:org scopes) |
| `GITHUB_ORG` | Your GitHub org name |
| `SLACK_BOT_TOKEN` | Slack bot token (xoxb-...) |
| `NOTION_TOKEN` | Notion integration token |
| `SMTP_USER` / `SMTP_PASSWORD` | Gmail SMTP credentials |
| `RESEND_API_KEY` | Resend.com API key (alternative to SMTP) |

> **Note:** The app works without API keys — all integrations are simulated and logged. Configure keys to enable real provisioning.

---

## Demo Flow

1. Open **http://localhost:5173**
2. Type: `Add Priya as Frontend Intern`
3. Agent asks for email, enter `priya@example.com`
4. Agent sends onboarding link, open `http://localhost:5173/onboard/{id}`
5. Complete the 6-step chat onboarding
6. View **Dashboard** to see Priya as Active with full audit log
7. Back in Admin: type `Remove Priya`, confirm, access revoked

---

## Project Structure

```
backend/app/
  main.py          FastAPI entry point
  config.py        Env-based settings
  database.py      SQLAlchemy setup
  models.py        DB models
  schemas.py       Pydantic schemas
  seed.py          Role seed data
  routers/         API endpoints
  services/        GitHub/Slack/Notion/Email/Agent
  utils/           Intent parser

frontend/src/
  pages/           AdminPage, OnboardingPage, DashboardPage
  components/      ChatInterface, EmployeeCard, AuditLogTable, etc.
  hooks/           useAdminChat, useOnboarding
  services/        API client
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/admin/command` | Send natural language command |
| GET | `/employee/{id}` | Get employee info |
| POST | `/employee/{id}/step` | Submit onboarding step |
| GET | `/dashboard/stats` | Dashboard statistics |
| GET | `/dashboard/employees` | List employees |
| GET | `/dashboard/logs` | Audit logs |
| GET | `/dashboard/roles` | Role configurations |
| POST | `/demo/reset` | Reset all demo data |
