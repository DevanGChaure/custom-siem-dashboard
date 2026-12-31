# SIEM Dashboard

A full-stack Security Information and Event Management (SIEM) platform built with **Flask**, **MongoDB (MongoEngine)**, **Redis Streams**, **Pydantic v2**, and **React / TypeScript (Vite)**.

This project follows the architecture of the reference SIEM backend and frontend in [`CarterPerez-dev/Cybersecurity-Projects`](https://github.com/CarterPerez-dev/Cybersecurity-Projects/tree/main/PROJECTS/intermediate/siem-dashboard).

---

## Status Snapshot

| Area | Status | Notes |
| --- | --- | --- |
| Backend core, config, extensions, decorators | Done | Minor pre-existing lint/`mypy` cleanup items remain |
| Backend MongoEngine models (6/6) | Done | `Base`, `User`, `LogEvent`, `CorrelationRule`, `Alert`, `ScenarioRun` |
| Backend normalizer & severity classifier | Done | Covered by `backend/tests/test_engine.py` |
| Backend APIs: Logs, Auth, Admin + CLI | Done | Live testing on `/v1/auth/register` & `/v1/auth/login` hit a `500` — pending diagnosis |
| Backend correlation engine | Not started | `engine/correlation.py` |
| Backend APIs: Alerts, Rules, Dashboard, Scenarios | Not started | Route files exist as empty placeholders |
| Backend scenario runner & YAML playbooks | Not started | `app/scenarios/` not created yet |
| Frontend source code | Not started | Dependencies installed (`package.json`, `pnpm-lock.yaml`, `node_modules/`), `src/` empty |
| Docker / Nginx / Compose configs | Not started | `conf/docker/{dev,prod}` and `conf/nginx` directories are empty |

---

## Current Progress (Completed)

### Backend — Foundation & Core
- [x] `backend/app/config.py` — Pydantic Settings (`MONGO_URI`, `MONGO_DB`, `REDIS_URL`, JWT, CORS, Redis Streams, correlation, pagination, rate limits)
- [x] `backend/app/extensions.py` — `init_mongo`, `close_mongo`, `init_redis`, `get_redis` (fixed from `close_redis`)
- [x] `backend/app/core/auth.py` — Argon2id hashing/verification, timing-safe login verify, JWT encode/decode (fixed `payload: dict[str, Any]`), Bearer/query token extraction
- [x] `backend/app/core/errors.py` — `AppError` hierarchy and Flask JSON error handlers (`404`, `405`, `500`)
- [x] `backend/app/core/rate_limiting.py` — Redis-backed Flask-Limiter + JSON `429` handler (fixed `structlog.get_logger()`)
- [x] `backend/app/core/serialization.py` — `serialize_value`, `serialize_document`, and `auto_serialize` (handles `Document`, `EmbeddedDocument`, `QuerySet`, `ObjectId`, `datetime`, Pydantic `BaseModel`, lists, dicts)
- [x] `backend/app/core/streaming.py` — `publish_event` (`XADD` with `maxlen`), `ensure_consumer_group` (`XGROUP CREATE` ignoring `BUSYGROUP`), `read_stream` (`XREADGROUP`), `ack_message` (`XACK`), `sse_generator` (`XREAD` from `$` with `: keepalive` and `: reconnecting`)
- [x] `backend/app/core/decorators/` — `endpoint` (JWT auth, role gating, JSON `500` error boundary), `R` (auto-serialization + tuple/SSE passthrough), `S` (Pydantic validation onto `g.validated`), `__init__.py`

### Backend — MongoEngine Models
- [x] `backend/app/models/Base.py` — Abstract `BaseDocument` (`created_at`, `updated_at`, `get_by_id`, `get_or_none`, `paginate`)
- [x] `backend/app/models/User.py` — `UserRole`, `User` (`find_by_*`, `*_exists`, `create_user`, `list_all`, `count_admins`, `update_profile`, `set_role`, `deactivate`, `activate`, `hard_delete`)
- [x] `backend/app/models/LogEvent.py` — `SourceType`, `Severity`, `LogEvent` (fields, indexes, `create_event`, `search`, pivot queries, `timeline_aggregation`, `severity_breakdown`, `top_sources`)
- [x] `backend/app/models/CorrelationRule.py` — `RuleType` (`threshold`, `sequence`, `aggregation`), `CorrelationRule` (`correlation_rules` collection, MITRE fields, `get_enabled_rules`)
- [x] `backend/app/models/Alert.py` — `AlertStatus` (`new` → `acknowledged` → `investigating` → `resolved` / `false_positive`), `Alert` (`create_from_rule` + `publish_event`, `update_status`, `get_with_events`)
- [x] `backend/app/models/ScenarioRun.py` — `RunStatus`, `ScenarioRun` (`start_run`, `get_active_runs`, atomic `increment_events`, `mark_completed`, `mark_stopped`, `mark_paused`, `mark_resumed`, `mark_error`, `set_speed`)

### Backend — Processing Engine (Partial)
- [x] `backend/app/engine/normalizer.py` — Decorator-registered `NORMALIZERS` for all 7 `SourceType` values + fallback to `generic`
- [x] `backend/app/engine/severity.py` — `classify()` with fixed event-type shortcuts and four regex severity tiers (`critical`, `high`, `medium`, `low`, fallback `info`)

### Backend — Implemented APIs, CLI & App Factory
- [x] **Logs (`/v1/logs`)** — `schemas/log_event.py`, `controllers/log_ctrl.py`, `routes/logs.py`
  - `GET /v1/logs` (filtered + paginated), `GET /v1/logs/<log_id>`, `POST /v1/logs/ingest` (`auth_required=False`), `GET /v1/logs/search`, `GET /v1/logs/stream` (SSE), `GET /v1/logs/pivot`
- [x] **Auth (`/v1/auth`)** — `schemas/auth.py`, `controllers/auth_ctrl.py`, `routes/auth.py`
  - `POST /v1/auth/register` (`10/minute`), `POST /v1/auth/login` (`10/minute`, timing-safe + Argon2 rehash on success), `GET /v1/auth/me`, `PATCH /v1/auth/me`
- [x] **Admin (`/v1/admin`)** — `schemas/admin.py`, `controllers/admin_ctrl.py`, `routes/admin.py`
  - `GET /v1/admin/users`, `GET /v1/admin/users/<user_id>`, `PATCH /v1/admin/users/<user_id>/role` (last-admin guard), `POST /v1/admin/users/<user_id>/deactivate`, `POST /v1/admin/users/<user_id>/activate`, `DELETE /v1/admin/users/<user_id>` (all gated with `UserRole.ADMIN`, self-action guards)
- [x] **CLI** — `backend/app/cli.py` (`flask admin create` to create or promote an admin)
- [x] **Routing & App Factory** — `routes/__init__.py` (`auth_bp`, `admin_bp`, `logs_bp` registered under `/v1`) and `app/__init__.py` (CORS, Mongo, Redis, error handlers, limiter, blueprints, CLI, `GET /health`)

### Tests & Tooling
- [x] `backend/pyproject.toml` & `uv.lock` (Python `>=3.14`, Flask, MongoEngine, Redis, Pydantic v2, PyJWT, pwdlib[argon2], structlog, ruff, mypy, ty, pytest)
- [x] `backend/tests/test_engine.py` — Unit tests for normalizer & severity classifier (no DB required)
- [x] `frontend/package.json` & `frontend/pnpm-lock.yaml` — Dependencies installed

---

## Known Issues to Fix

- [ ] **Diagnose `500` on `POST /v1/auth/register` and `POST /v1/auth/login`** — Observed during live testing against `http://localhost:5113` (while smoke tests with mocked DB passed). Check the Flask server traceback (likely MongoDB reachability on `localhost:27017` or an error inside `auth_ctrl` / `User` against the live DB/Redis instance). Note: `/v1/admin/users` also lacked `X-RateLimit-*` headers on that run, so confirm Redis connectivity on `localhost:6379`.
- [ ] **Pre-existing lint / `mypy` cleanup**:
  - `backend/app/core/errors.py` line 30: `status_code: 500` annotation instead of `status_code = 500`, plus unused `type: ignore` comments
  - `backend/app/core/auth.py`: blind `except Exception` (`BLE001`), import order, unused `type: ignore`
  - `backend/app/core/rate_limiting.py`: import order
  - `backend/app/models/Base.py`: missing return type annotation on `get_or_none`, unused `type: ignore`
  - `backend/app/models/User.py`: import order, unused `type: ignore`
  - `backend/app/models/LogEvent.py`: import order
  - `backend/main.py`: still contains the default `uv` placeholder (`Hello from backend!`)
  - `backend/app/extensions.py`: `Redis[str]` type-arg warning in `mypy`

---

## Progress to Be Made (Roadmap)

### 1. Backend — Correlation Engine
- [ ] `backend/app/engine/__init__.py`
- [ ] `backend/app/engine/correlation.py` — `CorrelationState` (sliding window + cooldown tracking), threshold/sequence/aggregation evaluators, `evaluate_rule`, `CorrelationEngine` daemon thread (Redis consumer group loop + TTL-cached rules), `start_engine`, `stop_engine`

### 2. Backend — Remaining APIs
- [ ] **Alerts (`/v1/alerts`)**: `schemas/alert.py`, `controllers/alert_ctrl.py`, `routes/alerts.py` (currently empty)
- [ ] **Rules (`/v1/rules`)**: `schemas/rule.py` (`ThresholdConditions`, `SequenceConditions`, `AggregationConditions`, CRUD/test schemas), `controllers/rule_ctrl.py` (including historical rule testing), `routes/rules.py` (currently empty)
- [ ] **Dashboard (`/v1/dashboard`)**: `schemas/dashboard.py`, `controllers/dashboard_ctrl.py`, `routes/dashboard.py` (currently empty)
- [ ] **Scenarios (`/v1/scenarios`)**: `schemas/scenario.py`, `controllers/scenario_ctrl.py`, `routes/scenarios.py` (currently empty)

### 3. Backend — Scenario Playback & Playbooks
- [ ] `backend/app/scenarios/__init__.py`
- [ ] `backend/app/scenarios/playbook.py` — YAML playbook loader & schema
- [ ] `backend/app/scenarios/runner.py` — Background playback runner (start, stop, pause, resume, speed, atomic event counter, normalize → classify → persist → publish)
- [ ] `backend/app/scenarios/playbooks/brute_force_lateral.yml`
- [ ] `backend/app/scenarios/playbooks/data_exfiltration.yml`
- [ ] `backend/app/scenarios/playbooks/phishing_c2.yml`
- [ ] `backend/app/scenarios/playbooks/privilege_escalation.yml`

### 4. Backend — Final Wiring & Entry Points
- [ ] `backend/app/controllers/__init__.py`
- [ ] Uncomment/register `dashboard_bp`, `alerts_bp`, `rules_bp`, and `scenarios_bp` in `backend/app/routes/__init__.py`
- [ ] Update `backend/app/__init__.py` to call:
  - `ensure_consumer_group(settings.LOG_STREAM_KEY)` and `ensure_consumer_group(settings.ALERT_STREAM_KEY)`
  - Orphaned `ScenarioRun.get_active_runs()` cleanup (`mark_stopped()`)
  - `start_engine()`
- [ ] Add `backend/wsgi.py` (production WSGI entry point)
- [ ] Add optional root `GET /` route or keep `/health` only

### 5. Backend — Testing
- [ ] Expand `backend/tests/` beyond `test_engine.py`:
  - Auth, admin, and CLI tests (register, login, rehash, `/me`, RBAC `403`, last-admin guard, self-action guards, `admin create`)
  - Log ingestion, search, pagination, pivot, and SSE stream tests
  - Serialization and decorator tests
  - Correlation engine tests (threshold, sequence, aggregation, sliding window, cooldown)
  - Alerts, rules (including dry-run test), dashboard aggregations, and scenario runner tests

### 6. Frontend (`frontend/`)
- [ ] Project configs: `index.html`, `vite.config.ts`, `tsconfig.json`, `tsconfig.app.json`, `tsconfig.node.json`, `biome.json`, `stylelint.config.js`, `.env.example`, favicons under `public/assets/`
- [ ] Base styles: `src/styles.scss` and `src/styles/` (`_fonts`, `_index`, `_mixins`, `_reset`, `_tokens`)
- [ ] Core app plumbing: `src/config.ts`, `src/main.tsx`, `src/App.tsx`, `src/core/lib/` (`api`, `errors`, `query`), `src/core/stores/` (`auth`, `stream`, `ui`), `src/core/charts/`, `src/core/app/` (`router`, `shell`, `protected-route`, `admin-route`)
- [ ] API layer: `src/api/types/` and `src/api/hooks/` (`useAuth`, `useAdmin`, `useLogs`, `useAlerts`, `useRules`, `useDashboard`, `useScenarios`, `useEventStream`)
- [ ] Pages (`src/routes/`): `landing`, `login`, `register`, `dashboard` (stat cards, event timeline, severity chart, top sources), `logs`, `alerts`, `rules`, `scenarios`, `admin`, `settings`

### 7. Infrastructure & Docs
- [ ] `compose.yml`, `dev.compose.yml`, `cloudflared.compose.yml`
- [ ] `conf/docker/dev/{flask,vite}.dockerfile` & `conf/docker/prod/{flask,vite}.dockerfile`
- [ ] `conf/nginx/{dev,prod}.nginx`, `nginx.conf`, `nginx.prod.conf`
- [ ] `.env.example`, `.dockerignore`, `justfile`, `DEMO.md`
- [ ] Fill out `backend/README.md` or consolidate documentation here

---

## Local Development

### 1. Environment (`backend/.env`)
`backend/app/config.py` reads `MONGO_URI` and `REDIS_URL` (not `MONGO_HOST_PORT` / `REDIS_HOST_PORT`). Ensure your local `.env` includes:

```env
MONGO_DB=siem
MONGO_URI=mongodb://localhost:27017/siem
REDIS_URL=redis://localhost:6379/0
```

### 2. Run the Backend (PowerShell)
```powershell
cd C:\Devang\Cyber\siem-dashboard\backend
.venv\Scripts\flask.exe --app app:create_app run --port 5113 --debug
```

### 3. Bootstrap an Admin User
```powershell
cd C:\Devang\Cyber\siem-dashboard\backend
.venv\Scripts\flask.exe --app app:create_app admin create --username admin --email admin@example.com
```

### 4. Run Tests & Checks
```powershell
cd C:\Devang\Cyber\siem-dashboard\backend
.venv\Scripts\python.exe -m pytest -v
.venv\Scripts\ruff.exe check app
.venv\Scripts\mypy.exe --ignore-missing-imports --warn-unused-ignores app
```

### 5. Watch Live Logs in Python (without `redis-cli`)
```powershell
cd C:\Devang\Cyber\siem-dashboard\backend
.venv\Scripts\python.exe -c "from types import SimpleNamespace; from app.extensions import init_redis; from app.core.streaming import sse_generator; init_redis(SimpleNamespace(config={'REDIS_URL':'redis://localhost:6379/0'})); any(print(c, end='', flush=True) for c in sse_generator('siem:logs', event_type='log'))"
```
