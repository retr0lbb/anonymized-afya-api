# Afya API — Project Merge & Integration Plan

## 1. Overview

This repository is the result of merging **two separate Python projects** into one. The merge is incomplete and the codebase currently has duplicated logic, broken imports, dead code, and conflicting architectural patterns. This document describes both original projects, catalogues every bug and inconsistency, and proposes a clean merged architecture.

---

## 2. The Two Original Projects

### 2.1 Project A — Flask API (the "old" project)

**Location of remnants:** `Application/`, `services/Services/`, `app.py`

A Flask API that exposed CRUD endpoints for a survey/event system (users, surveys, choices, moments, faculty interests). Key features:

| Feature | Details |
|---|---|
| **Database** | MySQL via SQLAlchemy (Flask-SQLAlchemy). Models lived under a `Domain/Entities/` folder (not present in repo — import paths reference it). |
| **Controllers** | Class-based controllers using `@staticmethod def setup_controller(app)` pattern, registered directly on the Flask `app` object. Located in `Application/Controllers/`. |
| **Services** | Static-method services in `services/Services/`. Each service calls `context.session` directly for DB operations. |
| **Error handling** | Pydantic `ErrorResponseModel` in `Application/Models/Responses/`. |
| **Excel export** | `DataService.transform_data_into_excel()` — Uses openpyxl to copy a template `.xlsx`, clear its rows, and fill it with today's survey data joined across all tables. This is the **pandas/xlsx algorithm** you mentioned. |
| **Web Scraper (bot)** | `services/Services/botService.py` + `ScrapeController.py` — Selenium headless Chrome scraper that looks up a doctor's name by CRM number from two different websites (CFM and CREMESP). Also reads from local CSV/TXT files as a cache. |
| **Email service** | `services/Services/emailService.py` — Queue-based email sender using SMTP (Ethereal test provider). |
| **Other service** | `services/Services/otherService.py` — An alternative CRM lookup that: (1) checks local `.txt` files by UF, (2) falls back to a SOAP API call to CFM's web service. |
| **CORS** | Configured in `app.py` with specific allowed origins. |
| **Deployment** | `start.sh` — Gunicorn + Nginx + Let's Encrypt on an EC2 instance. |
| **Config** | `Application/appsettings.json` — DB connection, AWS keys, token secret. |

### 2.2 Project B — Web Scraper Bot (now in `app/bot/`)

**Location of remnants:** `app/bot/bot_service.py`, `config/settings.py`, `app/utils/mergeData.py`

A standalone scraper that:
1. Merges multiple CSV files into one (`mergeData.py`).
2. Searches a merged CSV for a doctor by CRM.
3. Falls back to Selenium scraping (same two URLs as old project).

---

## 3. Current State of the Merge (in `app/`)

You started creating a new structure under `app/` with proper packages:

```
app/
├── __init__.py
├── _error/serverError.py          ✅ ErrorResponseModel (Pydantic) — works
├── api/
│   ├── __init__.py
│   ├── endpoints.py               ⚠️  Partially merged entrypoint
│   └── controllers/
│       ├── ChoicesController.py    ❌ Broken imports
│       ├── DataController.py       ❌ Broken imports, stub service
│       ├── FacultyInterestController.py  ⚠️  Works but delegates to service with Flask concerns
│       ├── MomentsController.py    ❌ Uses Blueprint pattern ≠ other controllers
│       ├── PersonController.py     ❌ Uses Blueprint pattern, stub service
│       └── SurveyController.py     ❌ Uses Blueprint pattern, stub service
├── bot/
│   ├── __init__.py
│   └── bot_service.py             ✅ Mostly works (minor bug)
├── db/
│   ├── db.sql                     ✅ Complete MySQL schema
│   └── setup/connection.py        ✅ SQLAlchemy context
├── models/
│   ├── ChoiceModel.py             ✅ Works
│   ├── FacultyInterestModel.py    ✅ Works
│   ├── MomentModel.py             ✅ Works
│   ├── PersonModel.py             ✅ Works
│   └── SurveyModel.py             ⚠️  Wrong import for FacultyInterestModel
├── services/
│   ├── ChoicesService.py          ❌ Stub — doesn't use DB
│   ├── DataService.py             ❌ Stub — empty placeholder
│   ├── FacultyInterestService.py  ⚠️  Has Flask `jsonify` in a service (anti-pattern)
│   ├── MomentsService.py          ❌ Stub — doesn't use DB
│   ├── PersonService.py           ❌ Stub — doesn't use DB
│   └── SurveyService.py          ❌ Stub — doesn't use DB
└── utils/
    ├── Afya_Base_100.xlsx         ✅ Excel template
    ├── mergeData.py               ✅ CSV merge utility
    └── out/
        └── AFYA_Atualizado.xlsx   ✅ Excel output
```

---

## 4. Complete Bug & Issue Catalogue

### 4.1 Broken / Wrong Imports

| File | Problem |
|---|---|
| `app/api/controllers/ChoicesController.py` L2 | `from services.ChoicesService import ...` — should be `from app.services...` |
| `app/api/controllers/ChoicesController.py` L3 | Imports `Application.Models.Responses.ErrorResponseModel` — should use `app._error.serverError` |
| `app/api/controllers/DataController.py` L3 | Same `Application.Models.Responses.ErrorResponseModel` import |
| `app/models/SurveyModel.py` L4 | `from models.FacultyInterestModel import ...` — should be `from app.models.FacultyInterestModel` |
| `app/services/FacultyInterestService.py` L14 | References undefined `ErrorResponseModel` |
| `app.py` L36 | References undefined `url_context` and `context` variables |

### 4.2 Architectural Inconsistencies

| Issue | Details |
|---|---|
| **Mixed controller patterns** | Some controllers use the old `class + setup_controller(app)` static method pattern (`ChoicesController`, `DataController`, `FacultyInterestController`). Others use Flask `Blueprint` (`PersonController`, `MomentsController`, `SurveyController`). Need to pick ONE. |
| **Stub services** | `PersonService`, `SurveyService`, `ChoicesService`, `MomentsService`, `DataService` in `app/services/` are empty stubs that lost all the real business logic from `services/Services/`. |
| **Flask concerns in service layer** | `FacultyInterestService.get_all()` calls `jsonify()` and returns HTTP tuples — this should be in the controller, not the service. |
| **Two entrypoints** | `app.py` (old) and `main.py` (new) both try to be the entrypoint. They import different things and neither works correctly. |
| **`endpoints.py` instantiates `ScrapeService()` at module level** | This means Chrome is launched the moment the module is imported. This blocks app startup if Chrome/chromedriver isn't available. |

### 4.3 Code Bugs

| File | Line | Bug |
|---|---|---|
| `app/bot/bot_service.py` | L131 | `name_td.text is not "null"` — uses `is not` for string comparison instead of `!=`. Always evaluates to `True`. |
| `services/Services/botService.py` | L81 | `scrap_using_url1(self, crm: str, uf: str)` — missing default value for `uf`, but the caller `scrape_site` calls it with only `crm`. Will crash with `TypeError`. (Fixed in `app/bot/bot_service.py` with `uf="SP"`) |
| `services/Services/botService.py` | L131 | Same `is not "null"` bug. |
| `services/Services/DataService.py` | L56-57 | SQL injection via f-string. Should use parameterized queries. |
| `services/Services/DataService.py` | L110 | `if len(data) <= 0:` — prints error but doesn't `return False`, processing continues with empty data. |
| `app.py` | L36 | `url_context` is never imported or defined — `NameError` at startup. |
| `app.py` | L39 | `context` is never imported — `NameError` at startup. |
| `start.sh` | L95 | Comment says "Backend Flask (Bradesco)" — wrong project name, should say "Afya". |
| `requirements.txt` | — | File is encoded as UTF-16 LE with BOM. `pip install -r` will fail on most systems. |
| `.env` | — | Contains **real AWS credentials** committed to the repo. Security issue. |

### 4.4 Missing Pieces

| Missing | Details |
|---|---|
| **`Domain/Entities/` folder** | The old services import from `Domain.Entities.*` but this folder doesn't exist. Models were migrated to `app/models/` but the services still reference the old path. |
| **`Infrastructure/Setups/` folder** | Old code imports `ConnectionSetup` and `LoggerSetup` from here — doesn't exist. |
| **`output/merged.csv`** | Referenced by bot's CSV lookup but the folder/file doesn't exist. |
| **`input/` folder with `.txt` files** | `otherService.py` reads CRM data from UF-specific `.txt` files — folder doesn't exist. |
| **Logger** | Old project had `Infrastructure.Setups.LoggerSetup.log` — completely missing. |

---

## 5. Proposed Merged Architecture

All code will live under `app/`. The old `Application/`, `services/`, `app.py` will be **deleted** after the merge is verified.

```
anonymized-afya-api/
├── app/
│   ├── __init__.py                 # Flask app factory: create_app()
│   ├── config.py                   # All configuration (DB URL, CORS origins, paths) from env vars
│   ├── extensions.py               # SQLAlchemy `db` instance, initialized without app
│   │
│   ├── errors/
│   │   ├── __init__.py
│   │   ├── models.py               # ErrorResponseModel (Pydantic)
│   │   └── handlers.py             # Global error handlers (404, 500, etc.)
│   │
│   ├── models/
│   │   ├── __init__.py             # Re-exports all models
│   │   ├── person.py               # PersonModel (SQLAlchemy)
│   │   ├── survey.py               # SurveyModel + association tables
│   │   ├── choice.py               # ChoiceModel
│   │   ├── moment.py               # MomentModel
│   │   └── faculty_interest.py     # FacultyInterestModel
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── person_service.py       # Full CRUD + validation (from old PersonService)
│   │   ├── survey_service.py       # Full CRUD + validation (from old SurveyService)
│   │   ├── choices_service.py      # Read-only (from old ChoicesService)
│   │   ├── moments_service.py      # Read-only (from old MomentsService)
│   │   ├── data_service.py         # Excel export logic (from old DataService) — FIXED SQL injection
│   │   ├── scrape_service.py       # Selenium CRM scraper (from bot_service.py) — lazy init
│   │   ├── email_service.py        # Queue-based email (from old emailService)
│   │   └── crm_lookup_service.py   # CSV + TXT + SOAP lookup (from otherService)
│   │
│   ├── api/
│   │   ├── __init__.py             # Blueprint registration
│   │   ├── person_routes.py        # Blueprint: /api/persons
│   │   ├── survey_routes.py        # Blueprint: /api/surveys
│   │   ├── choices_routes.py       # Blueprint: /api/choices
│   │   ├── moments_routes.py       # Blueprint: /api/moments
│   │   ├── faculty_interest_routes.py  # Blueprint: /api/interests
│   │   ├── data_routes.py          # Blueprint: /api/data
│   │   └── scrape_routes.py        # Blueprint: /api/doctors
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── merge_csv.py            # CSV merge utility
│   │   ├── validators.py           # CPF, email, phone validators
│   │   └── templates/
│   │       └── Afya_Base_100.xlsx  # Excel template
│   │
│   └── db/
│       └── schema.sql              # MySQL schema (for reference / manual setup)
│
├── data/                           # Runtime data directory (gitignored)
│   ├── input/                      # CRM lookup .txt/.csv source files
│   └── output/                     # Generated files (merged.csv, AFYA_Atualizado.xlsx)
│
├── main.py                         # Entrypoint: from app import create_app; app = create_app()
├── docker-compose.yaml             # MySQL dev container
├── requirements.txt                # Dependencies (re-encoded as UTF-8)
├── .env.example                    # Template for env vars (NO real credentials)
├── .gitignore                      # Updated to include data/, *.xlsx outputs, .env
├── start.sh                        # Deployment script (fixed naming)
└── README.md                       # Updated documentation
```

---

## 6. Key Design Decisions

### 6.1 App Factory Pattern (`create_app()`)

Instead of the current broken global `app` + scattered imports, we'll use Flask's app factory:

```python
# app/__init__.py
def create_app():
    app = Flask(__name__)
    app.config.from_object("app.config.Config")
    
    db.init_app(app)       # from extensions.py
    register_blueprints(app)
    register_error_handlers(app)
    
    with app.app_context():
        db.create_all()
    
    return app
```

### 6.2 All Controllers → Blueprints

Standardize on Flask `Blueprint` pattern (the modern approach). No more `class + setup_controller()`.

### 6.3 Service Layer = Pure Python (no Flask)

Services will receive data and return data. No `jsonify()`, no HTTP status codes. Controllers handle HTTP concerns.

### 6.4 Scraper Lazy Initialization

The `ScrapeService` will NOT be instantiated at import time. Instead, it will be created lazily on first request, or better yet, initialized via a factory method.

### 6.5 Configuration from Environment

All secrets and connection strings will come from `.env` via `python-dotenv`. No more hardcoded credentials. The AWS credentials currently committed in `.env` must be rotated.

### 6.6 Proper SQL Parameterization

The `DataService` SQL query will use SQLAlchemy `text()` with bound parameters instead of f-string interpolation.

---

## 7. Migration Mapping — Where Each Piece Goes

| Old Location | New Location | Notes |
|---|---|---|
| `Application/Controllers/PersonController.py` | `app/api/person_routes.py` | Rewritten as Blueprint |
| `Application/Controllers/SurveyController.py` | `app/api/survey_routes.py` | Rewritten as Blueprint |
| `Application/Controllers/ChoicesController.py` | `app/api/choices_routes.py` | Rewritten as Blueprint |
| `Application/Controllers/MomentsController.py` | `app/api/moments_routes.py` | Rewritten as Blueprint |
| `Application/Controllers/FacultyInterestController.py` | `app/api/faculty_interest_routes.py` | Rewritten as Blueprint |
| `Application/Controllers/DataController.py` | `app/api/data_routes.py` | Rewritten as Blueprint |
| `Application/Controllers/ScrapeController.py` | `app/api/scrape_routes.py` | Rewritten as Blueprint |
| `services/Services/PersonService.py` | `app/services/person_service.py` | Full logic preserved |
| `services/Services/SurveyService.py` | `app/services/survey_service.py` | Full logic preserved |
| `services/Services/ChoicesService.py` | `app/services/choices_service.py` | Full logic preserved |
| `services/Services/MomentsService.py` | `app/services/moments_service.py` | Full logic preserved |
| `services/Services/DataService.py` | `app/services/data_service.py` | SQL injection fixed, paths updated |
| `services/Services/botService.py` + `app/bot/bot_service.py` | `app/services/scrape_service.py` | Merged, best version of each method |
| `services/Services/emailService.py` | `app/services/email_service.py` | Preserved as-is (thread-based queue) |
| `services/Services/otherService.py` | `app/services/crm_lookup_service.py` | CSV + TXT + SOAP lookup |
| `app/models/*.py` | `app/models/*.py` | Keep, fix imports |
| `app/_error/serverError.py` | `app/errors/models.py` | Renamed for clarity |
| `Application/Models/Responses/ErrorResponseModel.py` | Deleted (duplicate) | Same code as `serverError.py` |
| `app/utils/mergeData.py` | `app/utils/merge_csv.py` | Standalone utility |
| `app/utils/Afya_Base_100.xlsx` | `app/utils/templates/Afya_Base_100.xlsx` | Template for Excel export |
| `config/settings.py` | `app/config.py` | Merged into unified config |
| `Application/appsettings.json` | Deleted | Replaced by `.env` + `config.py` |
| `app.py` | Deleted | Replaced by `app/__init__.py` factory |

---

## 8. Files to DELETE After Merge

These will be completely replaced by the new `app/` structure:

- `app.py` (root)
- `Application/` (entire directory)
- `services/` (entire directory)
- `config/` (entire directory)
- `app/api/endpoints.py` (replaced by blueprint registration)
- `app/api/controllers/` (replaced by `app/api/*_routes.py`)
- `app/bot/` (merged into `app/services/scrape_service.py`)
- `app/_error/` (moved to `app/errors/`)
- `app/utils/Afya_Base_100.xlsx` (moved to `app/utils/templates/`)
- `app/utils/out/` (moved to `data/output/`)

---

## 9. Execution Order

1. **Create `app/config.py`** — unified configuration from env vars
2. **Create `app/extensions.py`** — SQLAlchemy instance
3. **Fix `app/models/*.py`** — correct all imports to use `app.extensions.db`
4. **Create `app/errors/`** — models + global handlers
5. **Migrate services** — port full business logic from `services/Services/` into `app/services/`, fixing all bugs
6. **Create route blueprints** — `app/api/*_routes.py`, each importing from its service
7. **Create `app/__init__.py`** — app factory with blueprint registration
8. **Rewrite `main.py`** — simple `create_app().run()`
9. **Fix `requirements.txt`** — re-encode as UTF-8, add `openpyxl` if missing
10. **Create `.env.example`** — template without real credentials
11. **Update `.gitignore`** — add `data/`, `.env`, `*.xlsx` in output
12. **Delete old files** — `Application/`, `services/`, `app.py`, `config/`
13. **Update `README.md`** — new structure, setup instructions, endpoints
14. **Update `start.sh`** — fix project name references
15. **Update `docker-compose.yaml`** — no changes needed (already correct)

---

## 10. Open Questions

> **Q1:** The `emailService` — is this still needed in the merged project? It uses test credentials (Ethereal). Should I include it or skip it?

> **Q2:** The `otherService` (SOAP call to CFM web service + local `.txt` file lookup) — should this be merged as an alternative CRM lookup strategy alongside the Selenium scraper, or is it deprecated?

> **Q3:** The date-based filtering in `PersonController` and `SurveyController` has hardcoded dates (`2025-04-03`, `2025-04-09`, etc.) mapped to IDs 1, 2, 3. Should these be kept as-is, made configurable, or removed?

> **Q4:** The Excel export (`DataService`) filters data for **today only** (`datetime.now()`). Should this remain the behavior, or should it support a date range parameter?

> **Q5:** The `.env` file contains what appear to be real AWS credentials. These should be rotated immediately. Should I remove the `.env` from tracking and add it to `.gitignore`?

> **Q6:** Should I keep the CORS allowed origins list as-is, or make it configurable via env vars?
