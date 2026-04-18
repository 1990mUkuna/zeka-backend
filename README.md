# ZEKA Backend

Phase 1 backend scaffold using FastAPI + PostgreSQL + Redis.

This implementation starts with the data model first, then builds readable API modules on top.

## Stack
- FastAPI
- SQLAlchemy 2.0 (PostgreSQL)
- Redis
- JWT auth

## Project Structure
- app/core: configuration and security helpers
- app/db: SQLAlchemy base/session and Redis wiring
- app/models: Phase 1 domain models
- app/schemas: request/response contracts
- app/api/v1/routes: endpoint modules
- docs: product docs and ER diagram

## Quick Start
1. Copy env file:
   cp .env.example .env
2. Start PostgreSQL + Redis:
   docker compose up -d
3. Install dependencies:
   pip install -e .
4. Run API:
   uvicorn app.main:app --reload

## Phase 1 ER Diagram
- docs/phase1-er-diagram.md

## Implemented API Areas (initial)
- Auth:
  - POST /api/v1/auth/otp/request
  - POST /api/v1/auth/otp/verify
- Users:
  - GET /api/v1/users/me
  - PATCH /api/v1/users/me/profile
- Wallets:
  - POST /api/v1/wallets
  - GET /api/v1/wallets
  - POST /api/v1/wallets/top-up
  - GET /api/v1/wallets/{wallet_id}/transactions
- Events:
  - GET /api/v1/events
  - POST /api/v1/events/admin/local
- Challenges:
  - POST /api/v1/challenges
  - POST /api/v1/challenges/{challenge_id}/join
- Leaderboard:
  - GET /api/v1/leaderboard/province/{province}

## Notes
- `init_db()` currently creates tables on startup for quick local development.
- Production setup should move table creation to Alembic migrations.
- OTP currently returns `dev_code` for local testing; remove this in production.
