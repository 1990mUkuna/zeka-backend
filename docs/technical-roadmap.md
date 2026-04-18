# ZEKA Backend Technical Roadmap

## Architecture Direction
Recommended style: modular monolith first, service extraction later.

Why:
- faster iteration for phase 1
- simpler operational model
- clear path to split wallet, betting, and identity domains when scale requires

## Suggested Stack
- Runtime: Node.js 22 LTS
- Framework: NestJS or Fastify-based service
- Database: PostgreSQL
- Cache/queues: Redis
- Messaging: outbox pattern + queue workers
- Object storage: S3-compatible bucket for future media needs
- Observability: OpenTelemetry + Prometheus + Grafana
- API docs: OpenAPI 3.1

## Bounded Contexts
- Identity: auth, OTP, user profile
- Wallet: balances, ledger, top-up, withdrawals
- Betting: events, challenges, participation, settlement
- Ranking: province/commune leaderboards
- AdminOps: event verification, disputes, approvals

## Data Integrity Patterns
- double-entry inspired ledger semantics
- append-only transaction journal
- optimistic locking on wallet balance rows
- unique idempotency keys on money-moving operations
- outbox table for reliable provider/webhook side effects

## Delivery Plan

### Sprint 1-2: Platform Skeleton
- repository bootstrap
- CI pipeline
- lint, test, and migration tooling
- auth skeleton + OTP provider interface
- PostgreSQL schema baseline

Exit criteria:
- deployable API skeleton in staging
- health checks and structured logs enabled

### Sprint 3-4: Identity + Wallet Core
- OTP request/verify
- user profile and location model
- wallet creation on user onboarding
- wallet ledger write path with idempotency
- top-up intent + provider callback simulation

Exit criteria:
- users can register and see wallet updates from top-up test flows

### Sprint 5-6: ZEKA Bet Core
- event catalog ingestion interface
- challenge creation and invite links
- join flow with stake lock
- settlement service with fee split
- transaction-level reconciliation checks

Exit criteria:
- complete challenge lifecycle works in staging with deterministic tests

### Sprint 7: Admin + Leaderboards
- admin result confirmation for local events
- province/commune ranking aggregation jobs
- moderation and dispute action logging

Exit criteria:
- local event to payout flow supported with admin guardrails

### Sprint 8: Hardening + Launch Readiness
- load testing and bottleneck fixes
- anti-fraud rule pass (velocity, suspicious joins, withdrawal anomalies)
- runbooks and on-call readiness
- go-live checklist and rollback plans

Exit criteria:
- launch gate sign-off by product, engineering, and finance ops

## Risk Register (Top 5)
- payment rail instability across providers
- settlement disputes for local events
- fraud spikes during early growth
- OTP abuse and account farming
- operational complexity in dual-country rollout

## Mitigations
- provider abstraction with failover strategy
- dual-control admin settlement for manual events
- transaction risk scoring and withdrawal holds
- strict rate limits + device/account heuristics
- country-aware feature flags and gradual rollout

## KPI Baseline for Phase 1
- day-30 retained bettors
- average top-up success rate
- settlement completion time
- withdrawal completion SLA
- disputes per 1,000 settled challenges
