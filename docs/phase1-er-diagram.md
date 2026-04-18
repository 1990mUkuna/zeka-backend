# ZEKA Phase 1 Data Model (ER)

This is the first implementation ER model for:
- OTP + JWT auth
- user profile setup
- multi-wallet ledger
- single bets + challenge bets
- admin/local event ingestion
- province leaderboard

## Mermaid ER Diagram

```mermaid
erDiagram
    USERS ||--o{ OTP_CODES : receives
    USERS ||--o{ WALLETS : owns
    WALLETS ||--o{ WALLET_TRANSACTIONS : records

    USERS ||--o{ GROUPS : creates
    GROUPS ||--o{ GROUP_MEMBERS : has
    USERS ||--o{ GROUP_MEMBERS : joins

    EVENTS ||--o{ SINGLE_BETS : underlies
    USERS ||--o{ SINGLE_BETS : places
    WALLETS ||--o{ SINGLE_BETS : funds

    EVENTS ||--o{ CHALLENGE_BETS : underlies
    USERS ||--o{ CHALLENGE_BETS : creates
    CHALLENGE_BETS ||--o{ CHALLENGE_PARTICIPANTS : has
    USERS ||--o{ CHALLENGE_PARTICIPANTS : joins
    WALLETS ||--o{ CHALLENGE_PARTICIPANTS : funds

    USERS ||--o{ LEADERBOARD_ENTRIES : ranks

    USERS {
      uuid id PK
      string phone UNIQUE
      datetime phone_verified_at
      string full_name
      string username UNIQUE
      string province
      boolean is_active
      datetime created_at
      datetime updated_at
    }

    OTP_CODES {
      uuid id PK
      uuid user_id FK
      string phone
      string code_hash
      string purpose
      datetime expires_at
      datetime consumed_at
      int attempts
      datetime created_at
    }

    WALLETS {
      uuid id PK
      uuid user_id FK
      string name
      string currency
      numeric available_balance
      boolean is_default
      string status
      datetime created_at
      datetime updated_at
    }

    WALLET_TRANSACTIONS {
      uuid id PK
      uuid wallet_id FK
      string tx_type
      string direction
      numeric amount
      string status
      string reference_type
      uuid reference_id
      string idempotency_key UNIQUE
      datetime created_at
    }

    GROUPS {
      uuid id PK
      string name
      string province
      uuid created_by_user_id FK
      datetime created_at
    }

    GROUP_MEMBERS {
      uuid id PK
      uuid group_id FK
      uuid user_id FK
      string role
      datetime created_at
    }

    EVENTS {
      uuid id PK
      string source
      string external_event_id
      string competition
      string title
      datetime starts_at
      string status
      json result_payload
      uuid created_by_admin_id FK
      datetime created_at
      datetime updated_at
    }

    SINGLE_BETS {
      uuid id PK
      uuid user_id FK
      uuid wallet_id FK
      uuid event_id FK
      string selection
      numeric stake_amount
      numeric odds
      string status
      numeric payout_amount
      datetime created_at
      datetime settled_at
    }

    CHALLENGE_BETS {
      uuid id PK
      uuid creator_user_id FK
      uuid event_id FK
      string mode
      numeric stake_amount
      string invite_type
      string invite_phone
      string invite_link_token UNIQUE
      string status
      datetime expires_at
      string winner_side
      numeric gross_pool
      numeric platform_fee
      numeric net_payout
      datetime created_at
      datetime settled_at
    }

    CHALLENGE_PARTICIPANTS {
      uuid id PK
      uuid challenge_bet_id FK
      uuid user_id FK
      uuid wallet_id FK
      string side
      numeric stake_amount
      string status
      datetime created_at
    }

    LEADERBOARD_ENTRIES {
      uuid id PK
      string period_type
      date period_start
      string province
      uuid user_id FK
      int points
      numeric winnings_amount
      int rank
      datetime updated_at
    }
```

## Key Business Constraints
- A user can own multiple wallets.
- Challenge participants must have equal stake amount per side.
- Challenge payout formula: winner receives total pool minus 10% platform fee.
- Event source can be API-Football or admin-created local events.
- Province leaderboard is computed from settled winnings and win activity.
