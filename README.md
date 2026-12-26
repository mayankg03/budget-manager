# Budget Manager

[![Platform - Windows](https://img.shields.io/badge/Platform-Windows%20%7C%20Android-blue?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/mayankg03/budget-manager)
[![Engine - Flet Flutter](https://img.shields.io/badge/Engine-Flet%20(Flutter)-02569B?style=for-the-badge&logo=flutter&logoColor=white)](https://flet.dev)
[![Database - SQLite](https://img.shields.io/badge/Local%20Storage-SQLite3-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org)
[![Cloud - Supabase](https://img.shields.io/badge/Cloud%20Sync-Supabase%20Postgres-3ECF8E?style=for-the-badge&logo=supabase&logoColor=white)](https://supabase.com)
[![Build - CI/CD](https://img.shields.io/badge/Build-GitHub%20Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/mayankg03/budget-manager/actions)
[![License - MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

An enterprise-grade, offline-first personal finance and double-entry ledger application targeting Windows (`.exe`) and Android (`.apk`). Built on Python and the Flutter engine via Flet, the system operates with zero cloud dependency using local SQLite window functions for running balance calculations, paired with an asynchronous, bidirectional Supabase PostgreSQL synchronization engine.

---

## Architecture & System Topology

The application adheres to an **offline-first local replica pattern**. Local disk I/O occurs instantaneously; remote synchronizations run asynchronously without blocking user interactions.

```text
┌────────────────────────────────────────────────────────────────────────┐
│                        CLIENT RUNTIME LAYER                            │
│                                                                        │
│   ┌────────────────────────┐              ┌────────────────────────┐   │
│   │   Windows Desktop UI   │              │   Android Mobile UI    │   │
│   │ (Material 3 Clamped)   │              │  (Edge-to-Edge Touch)  │   │
│   └───────────┬────────────┘              └───────────┬────────────┘   │
│               │                                       │                │
│               └───────────────────┬───────────────────┘                │
│                                   │                                    │
│                                   ▼                                    │
│                       ┌───────────────────────┐                        │
│                       │   Flet Core Engine    │                        │
│                       │   (Python / Flutter)  │                        │
│                       └───────────┬───────────┘                        │
└───────────────────────────────────┼────────────────────────────────────┘
                                    │ Direct Local Disk I/O (< 1ms)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                      LOCAL PERSISTENCE ENGINE                          │
│                                                                        │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ SQLite Engine (~/.budget_manager/budget_manager.db)            │   │
│   │                                                                │   │
│   │ • Primary Keys: Cryptographic UUIDv4                           │   │
│   │ • Window Function: Real-time running balance auto-healing      │   │
│   │ • Dirty-Tracking: is_synced flag (0 = Pending, 1 = Reconciled) │   │
│   └───────────────────────────────┬────────────────────────────────┘   │
└───────────────────────────────────┼────────────────────────────────────┘
                                    │
                                    │ Asynchronous Two-Phase Replication
                                    │ (Push Unsynced -> Pull Deltas)
                                    ▼
┌────────────────────────────────────────────────────────────────────────┐
│                        REMOTE CLOUD RELAY                              │
│                                                                        │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ Supabase PostgreSQL Cluster (Hosted DBaaS)                     │   │
│   │                                                                │   │
│   │ • Schema: Identical UUID DDL with timestamp indices            │   │
│   │ • Security: Row Level Security (RLS) declarative policies      │   │
│   │ • Idempotency: ON CONFLICT (id) DO UPDATE Upserts              │   │
│   └────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## Core Technical Features

### 1. Zero-Latency Local Execution
* **Asynchronous Writes:** Transactions commit to SQLite immediately. Network failures or airplane mode do not impede operation.
* **Deterministic Self-Healing Balance:** Running wallet totals are computed via SQL window functions:
  $$\text{Balance}_t = \sum_{i=1}^{t} (\text{Income}_i - \text{Expense}_i) \quad \text{ordered by } (\text{date}, \text{created\_at})$$
  Ensures identical mathematical states across multiple devices even with out-of-order sync arrivals.

### 2. Multi-Horizon Financial Health & Analytics
* **Savings Horizon Calculations:** Simultaneous runtime calculation of Monthly Net, Fiscal Quarter Net, and All-Time Cumulative savings.
* **Dynamic Budget Rollover:** Positive unspent budget margins from previous billing cycles automatically carry over into the active month's operational allowance.
* **Real-Time Safe-to-Spend:** Calculates a daily threshold based on remaining monthly budget caps divided by active days left in the cycle.
* **Payment Channel Segmentation:** Tracks liquidity distribution across UPI, Cash, and Card/Bank instruments.

### 3. Peer Debt Separation Engine
* **Asset / Liability Separation:** Distinguishes between consumption expenses and peer debt (`LENT` / `BORROWED`).
* **Non-Invasive Cashflow Math:**
  * `LENT`: Accounted as an asset receivable; does not inflate personal consumption expense metrics.
  * `BORROWED`: Accounted as a liability payable; does not inflate personal income metrics.

### 4. Data Privacy & Mobility
* **In-Flight UI Masking:** Instant masking toggle (`VISIBILITY`) masking net available liquid balances (`₹ ••••••••`) for privacy in public spaces.
* **Standardized CSV Streaming:** Multi-interval statement generator with native OS file dialog binding (`ft.FilePicker`).
* **Cryptographic Backup Engine:** JSON-based state export and import utilities for manual data transfers without cloud reliance.

---

## Data Schema Specification

The database utilizes synchronized schemas between local SQLite and remote PostgreSQL:

| Column Name | Type | Constraints | Description |
|---|---|---|---|
| `id` | `TEXT` / `UUID` | `PRIMARY KEY` | Cryptographically generated UUIDv4 to eliminate multi-device ID collisions. |
| `amount` | `REAL` / `NUMERIC` | `NOT NULL, CHECK (amount > 0)` | Absolute transaction value in primary currency. |
| `type` | `TEXT` | `NOT NULL` | Transaction class: `INCOME`, `EXPENSE`, `LENT`, or `BORROWED`. |
| `category` | `TEXT` | `NOT NULL` | Top-level taxonomy classifier (e.g., Food, Academics, Living). |
| `sub_category` | `TEXT` | `NULLABLE` | Secondary classifier (e.g., Groceries, Fuel, Course Books). |
| `payment_mode` | `TEXT` | `NOT NULL` | Instrument type: `UPI`, `CASH`, or `CARD`. |
| `description` | `TEXT` | `NULLABLE` | Contextual narrative or counterparty identifier. |
| `date` | `TEXT` / `DATE` | `NOT NULL` | ISO-8601 representation (`YYYY-MM-DD`) of transaction occurrence. |
| `created_at` | `TEXT` / `TIMESTAMPTZ`| `DEFAULT CURRENT_TIMESTAMP` | High-precision audit timestamp for deterministic sequence sorting. |
| `is_synced` | `INTEGER` / `BOOLEAN` | `DEFAULT 0` | Local sync state flag (`0` = Dirty, `1` = Synchronized). |

---

## Project Structure

```text
budget-manager/
├── .github/
│   └── workflows/
│       └── build_apk.yml       # Cloud-hosted Android CI/CD build pipeline
├── app/
│   ├── __init__.py             # Dual-mode execution path resolution
│   ├── analytics.py            # Multi-tier savings & CSV statement generator
│   ├── config.py               # Enterprise config & cloud endpoint bindings
│   ├── database.py             # SQLite window-function engine & JSON backup
│   ├── main.py                 # Material 3 responsive UI & event loop
│   ├── models.py               # Pydantic data contracts & validation schemas
│   └── sync_service.py         # Two-phase asynchronous cloud sync engine
├── .gitignore                  # Git exclusions for build outputs and caches
├── build_windows.ps1           # Standalone Windows compilation script
├── LICENSE                     # MIT Open-Source License
├── README.md                   # System documentation and architecture manual
├── requirements.txt            # Locked upstream dependencies
└── supabase_unified.sql        # Remote DDL and Row Level Security definitions
```

---

## Local Setup & Quickstart

### Prerequisites
* **Python Runtime:** Python $\ge$ 3.10
* **Package Manager:** `pip`
* **Version Control:** `git`

### Installation Procedure

1. **Clone repository and enter project directory:**
   ```bash
   git clone https://github.com/mayankg03/budget-manager.git
   cd budget-manager
   ```

2. **Initialize isolated virtual environment:**
   * **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   * **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install pinned dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Database & Credentials (Optional):**
   * Execute `supabase_unified.sql` in your Supabase project's SQL Editor.
   * Edit `app/config.py` with your environment values:
     ```python
     self.SUPABASE_URL = "https://your-project.supabase.co"
     self.SUPABASE_KEY = "your-public-anon-jwt-token"
     ```

5. **Launch development instance:**
   ```bash
   flet run app/main.py
   ```

---

## Compilation & Binary Packaging

### 1. Windows Desktop Target (`.exe`)

The project utilizes PyInstaller via Flet to produce a standalone executable without requiring Microsoft Visual Studio C++ compilers:

```powershell
powershell -ExecutionPolicy Bypass -File .\build_windows.ps1
```

The resulting binary will be generated at:
```text
dist/BudgetManager.exe
```

### 2. Android Mobile Target (`.apk`)

Automated cloud compilation is configured using GitHub Actions (`.github/workflows/build_apk.yml`), running on an Ubuntu virtual runner with Android SDK 34 and Flutter pre-installed:

1. Commit and push any code changes to the default branch:
   ```bash
   git push origin main
   ```
2. Navigate to your GitHub repository's **Actions** tab.
3. Select the active **Build Android APK** workflow.
4. Download the signed production artifact from the **Artifacts** panel:
   ```text
   BudgetManager-Android-Release.apk
   ```

---

## Security Threat Model & Protections

* **Zero Plaintext Key Leakage:** Supabase credentials use anonymous public JWT tokens governed by database-level Row Level Security policies.
* **Isolated File System Boundary:** Local SQLite databases reside within user-scoped application directories (`~/.budget_manager/`), preventing unauthorized multi-tenant access on shared workstations.
* **Local Data Destruction Safeguards:** Destruction of local ledger records is protected by a multi-step confirmation threshold within the diagnostics interface.

---

## License

This project is open-source software licensed under the [MIT License](LICENSE).
