# AGENTS.md

## Repo Shape
- LangNote is a microservice app: a **gateway service** plus five independent FastAPI services under `services/`, shared Python helpers in `libs/common`, and a Next.js App Router frontend in `frontend`.
- All external API traffic enters through `gateway-service` (port 8000), which reverse-proxies to the appropriate downstream service by path prefix. Downstream service ports are internal-only in compose/k8s.
- Service ports and DBs: `gateway-service` 8000/stateless, `auth-service` 8001/`auth_db`, `user-service` 8002/`user_db`, `notebook-service` 8003/`notebook_db`, `note-service` 8004/`note_db`, `ai-service` 8005/stateless in compose.
- Backend layering is intentional: `api/` is HTTP only, `domain/` has entities/repository interfaces with no framework imports, `services/` holds use cases, and `infrastructure/` holds SQLAlchemy/repos/migrations.
- Each service owns its database. Do not join across service DBs; use HTTP or JWT claims for cross-service facts.

## Gateway Route Table
| Path prefix       | Upstream service  |
|-------------------|-------------------|
| `/auth/**`        | auth-service      |
| `/.well-known/**` | auth-service      |
| `/users/**`       | user-service      |
| `/notebooks/**`   | notebook-service  |
| `/notes/**`       | note-service      |
| `/ai/**`          | ai-service        |

The gateway forwards the `Authorization` header unchanged. JWT validation remains in each downstream service. `gateway-service` has no database and no Alembic config.

## Commands
- Full local stack from repo root: `cp .env.example .env` then `docker compose -f infra/docker/docker-compose.yml up --build`.
- Compose runs Postgres plus all services/frontend; service startup runs `alembic upgrade head`, and `auth-service` persists generated RSA keys in the `authkeys` Docker volume.
- Gateway on host: from `services/gateway-service`, install `pip install -r requirements-dev.txt`, then `uvicorn app.main:app --reload --port 8000` (set `GATEWAY_*` env vars from `.env`).
- One backend service on host: from `services/<svc>`, install `pip install -r requirements-dev.txt && pip install ../../libs/common`, apply `alembic upgrade head`, then run `uvicorn app.main:app --reload --port <port>`.
- Backend tests are per service: from `services/<svc>`, run `pytest`; run one test with `pytest tests/test_file.py::test_name`.
- Frontend commands are from `frontend`: `npm install`, `npm run dev`, `npm run build`, `npm run lint`. There is no root package manager workspace.

## Auth And Env
- `auth-service` signs RS256 tokens and publishes `GET /.well-known/jwks.json`; downstream services verify locally via `langnote_common.jwt_verify` and cached JWKS.
- Access tokens carry `sub` and `premium`; `ai-service` premium gating uses `claims.premium` in the service layer.
- Env prefixes: `GATEWAY_`, `AUTH_`, `USER_`, `NOTEBOOK_`, `NOTE_`, `AI_`, plus frontend `NEXT_PUBLIC_*`; see `.env.example` for exact names.
- `auth-service` provisions profiles by calling `user-service` on registration; `user-service` has an unauthenticated `/internal/users/{user_id}` endpoint for v1 internal network use.

## Migrations And Tests
- Alembic config is per service (`services/<svc>/alembic.ini`) and reads the service `database_url` from `app.core.config`; generate migrations from that service directory.
- Migration env files import model modules to register `Base.metadata`; preserve those imports when editing migrations.
- Test pattern is intentionally isolated: use SQLite temp DBs or fake repositories, override FastAPI dependencies, and use `httpx.ASGITransport` instead of calling live services.
- `requirements-dev.txt` includes test-only dependencies; install `libs/common` locally before running service tests outside Docker.
- `gateway-service` tests use a stub `httpx.AsyncBaseTransport` so no upstream services are required.

## Frontend Integration
- The browser talks to all services through the single gateway at `NEXT_PUBLIC_GATEWAY_URL` (default `http://localhost:8000`). The five per-service `NEXT_PUBLIC_*` variables are replaced by this one.
- `frontend/src/lib/api.ts` builds all Axios clients from `NEXT_PUBLIC_GATEWAY_URL`; path prefix routing is handled by the gateway, not the frontend.
- Tokens are stored in `localStorage` as `langnote.access` and `langnote.refresh`; avoid server-only assumptions in client components that touch tokens.

## Instruction Sources
- `development.instructions.md` documents product intent and stack choices; keep AGENTS focused on operational/codebase facts rather than duplicating that prose.
