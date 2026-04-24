# Anonymized Afya Backend

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey?style=flat-square)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-red?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-compose-blue?style=flat-square)

#### SHORT — [en-US]
Refactored replica of a production backend built for Afya events across Brazil. The original code cannot be shared due to legal restrictions. This version uses fake data (`/api/fake`) to fully reproduce the original behavior. Focus: improved code quality, architecture, and maintainability — with measurable performance gains on key operations.

#### SHORT — [pt-BR]
Uma réplica remodelada do backend de produção desenvolvido para eventos da Afya em todo o Brasil. O código original não pode ser compartilhado por implicações legais. Esta versão usa dados falsos (`/api/fake`) para reproduzir completamente o comportamento original. Foco: melhorar a qualidade do código, a arquitetura do sistema e a manutenibilidade do projeto — com ganhos de performance mensuráveis nas operações principais.

---

Refactored replica of a production backend built for **Afya events across Brazil**, developed during my time at **PicBrand**. The original codebase cannot be shared due to legal restrictions — this version uses fake data (`/api/fake`) to fully reproduce the original behavior, while focusing on architecture improvements, code quality, and measurable performance gains.

---

## Performance Improvements

| Area | Before | After | Gain |
|---|---|---|---|
| Scraper search | 22s | < 4s | **-82%** |
| Excel export (50k rows) | ~17,698 ms | ~6,000 ms | **-66%** |
| API listing (50k rows, unpaginated) | ~17s | 32 ms | **-99.8%** |
| Doctor lookup (200k+ records) | no system | < 2s | **built from scratch** |

---

## My Contributions

### Scraper optimization — 22s → < 4s
Reduced search time by switching to **headless Chrome** and implementing **lazy initialization** — the browser only starts on the first request instead of at application startup.

### Dynamic Excel export — 17,698 ms → ~6,000 ms
Built the entire export feature from scratch using **pandas**. Capable of processing 50k records in ~6 seconds in synchronous mode. The original had no efficient bulk export solution.

### Cursor-based pagination — ~17s → 32 ms
Replaced unpaginated endpoints that returned full datasets with **cursor-based pagination** and added search indexes to the database. A query that previously returned 50k rows in ~17s now responds in 32ms.

### Doctor lookup system — built from scratch
Designed and implemented a full physician lookup system that aggregates CRM records from **all Brazilian states**. Covers 200k+ registered doctors with response times under 2 seconds. Previously, this required manually merging CSVs with no search infrastructure.

### SOAP protocol integration
Created a route that consumed an external **legacy API via SOAP protocol**, enabling interoperability with an older government-side service.

### Fallback systems
Added graceful fallback handling for both the **scraper** and the **dashboard** to prevent full failures on partial errors.

---

## Architecture

The original project was split into two separate codebases (API + scraper bot) with no clear boundaries, inconsistent naming, and tight coupling. This version consolidates both into a single project with a clean layered structure.

#### Legacy structure (API)
```
.
├── Application/        # controllers, error handling, core configs
├── Domains/
│   └── Entities/       # SQLAlchemy models
├── Infra/              # database initialization, connections, logging
├── Services/
│   └── Services/       # business logic
└── app.py
```

#### Legacy structure (Scraper)
```
.
├── controllers/
├── inputs / outputs/   # CSV/XLSX handling
├── service/            # scraping logic
├── app.py
└── merge_data.py
```

#### Refactored structure (unified)
```
.
├── app/
│   ├── api/            # HTTP layer (routes/controllers)
│   ├── errors/         # Centralized error handling
│   ├── models/         # Domain entities (ORM models)
│   ├── providers/      # External dependencies (Faker)
│   ├── services/       # Business logic and use cases
│   └── utils/
│       └── templates/  # XLSX templates
├── data/
│   └── output/
├── specs/
├── main.py
├── docker-compose.yaml
├── requirements.txt
└── .env
```

> The original plan targeted AWS deployment, but the system ran locally during events due to unreliable internet access on-site.

---

## Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/persons` | Paginated user listing (cursor-based) |
| POST | `/persons` | Create a new user |
| POST | `/seed` | Bulk generate fake users with Faker |
| GET | `/persons/by-date` | Filter users by date |
| GET | `/surveys` | List all surveys |
| POST | `/surveys` | Create a new survey |
| GET | `/surveys/by-date` | Filter surveys by date |
| GET | `/choices` | List all choices |
| GET | `/moments` | List all moments |
| GET | `/interests` | List all academic interests |
| GET | `/data/update` | Download Excel export |
| GET | `/doctors/123456` | Lookup doctor by CRM (URL param) |
| POST | `/doctors` | Lookup doctor by CRM (request body) |

---

## Tech Stack

- **Python** · **Flask** · **SQLAlchemy**
- **Selenium** (headless Chrome scraping)
- **pandas** (bulk data processing and Excel export)
- **Faker** (mock data generation)
- **Docker** (containerized setup)
- **SOAP** (legacy API integration)

---

## Context

This project was part of a four-component system used at multiple Afya events across Brazil:

- A **frontend** for form input (totem-based)
- A **dashboard** for event data visualization
- **This backend API** for handling submissions and data processing
- A **scraping service** for validating user-submitted data

Due to legal constraints, all shared code is fully anonymized. The original code was developed under tight event deadlines with minimal emphasis on testing or documentation — this refactor addresses those gaps.