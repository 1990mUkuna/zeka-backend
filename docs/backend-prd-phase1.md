# ZEKA Backend PRD - Phase 1

## Objective
Deliver a production-grade backend for onboarding, wallet operations, and ZEKA Bet settlement in Kinshasa and Luanda.

## Scope
In scope:
- OTP authentication
- user profile and region assignment
- CDF wallet ledger
- wallet top-up and withdrawal orchestration
- challenge betting lifecycle
- result ingestion and settlement
- platform fee accounting (10%)
- leaderboards (province/commune)
- admin moderation for local events

Out of scope (Phase 1):
- SavaneBrain gameplay engine
- KongoGrid engine
- Likelemba cycle automation
- video workloads for DefiDanse

## Personas
- Player: creates and joins bets
- Spectator: follows rankings and outcomes
- Admin: verifies local events and handles disputes
- Finance Ops: reconciles wallet rails and settlement reports

## Non-Functional Requirements
- Availability: 99.9% monthly target
- P95 API latency: < 350 ms for read endpoints
- Settlement finality: < 60 seconds after confirmed result
- Idempotency guaranteed for money-moving endpoints
- Immutable ledger trail for all balance changes
- Audit-ready admin actions with actor and timestamp

## Core Domain Model

### User
- id (UUID)
- phone (E.164)
- phone_verified_at
- display_name
- country (CD | AO)
- province
- commune_or_city
- kyc_level
- status (active, suspended)
- created_at, updated_at

### Wallet
- id
- user_id
- currency (CDF)
- available_balance
- locked_balance
- status

### WalletTransaction
- id
- wallet_id
- type (topup, withdraw, stake_lock, stake_release, payout, fee)
- amount
- direction (credit/debit)
- reference_type
- reference_id
- idempotency_key
- provider_ref
- created_at

### Event
- id
- category (sports, local)
- provider_source
- external_event_id
- title
- scheduled_at
- status (scheduled, in_progress, final)
- result_payload

### Challenge
- id
- creator_user_id
- event_id
- market_type
- creator_pick
- stake_amount
- visibility (friend, group, commune, public)
- invite_link_token
- status (open, locked, settled, canceled)
- expires_at

### ChallengeParticipant
- id
- challenge_id
- user_id
- pick
- stake_amount
- lock_status
- joined_at

### Settlement
- id
- challenge_id
- gross_pool
- platform_fee
- net_pool
- winner_user_id
- settled_at
- settlement_ref

## API Surface (Initial)

### Auth
- POST /auth/otp/request
- POST /auth/otp/verify
- POST /auth/refresh

### Users
- GET /users/me
- PATCH /users/me/profile
- PATCH /users/me/location

### Wallet
- GET /wallet
- GET /wallet/transactions
- POST /wallet/topups
- POST /wallet/topups/{id}/confirm
- POST /wallet/withdrawals
- POST /wallet/withdrawals/{id}/confirm

### Events
- GET /events
- GET /events/{id}

### Challenges
- POST /challenges
- GET /challenges/{id}
- POST /challenges/{id}/join
- POST /challenges/{id}/cancel
- GET /challenges?status=open

### Settlement and Rankings
- POST /admin/events/{id}/result
- POST /admin/challenges/{id}/settle
- GET /leaderboards/provinces
- GET /leaderboards/communes

## Critical Business Rules
- Stakes are locked on join, not at settlement.
- User cannot join own challenge unless specifically enabled by product config.
- Challenge cannot settle without final event result.
- Platform fee = 10% of gross pool, rounded per finance policy.
- All monetary writes require idempotency key.
- Withdrawals require balance check and anti-fraud checks.

## Security and Compliance Baseline
- OTP rate limits by phone and IP
- Device fingerprint signals for anomaly detection
- RBAC for admin endpoints
- Signed webhooks for payment providers
- Encrypted PII at rest
- Full request audit trail for regulated actions

## Observability
- Correlation IDs across all requests
- Structured logs for all money movements
- Metrics:
  - challenge create/join/settle counts
  - top-up success rate by provider
  - withdrawal failure reasons
  - settlement delay histogram

## Release Acceptance Criteria
- End-to-end flow works:
  1) phone verify
  2) top-up
  3) create challenge
  4) opponent joins
  5) result confirmed
  6) wallet payout settled
- Ledger balances reconcile to zero drift against transaction journal.
- Admin can settle local events manually with dual-control approval.
