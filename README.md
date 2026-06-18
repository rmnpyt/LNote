# LangNote — a language learning notebook

A web-based language learning notebook. Users create notebooks per target language,
add words/expressions with explanations, examples, translations, tags and categories,
search their notes, and (premium) use AI assistance for explanation, related-expression
suggestions, and category suggestions.

This repo is a **microservice** implementation: each service is an independent FastAPI
application with its own PostgreSQL database. All external API traffic enters through a
**gateway service** that reverse-proxies requests by URL path prefix. Services trust
each other via asymmetric JWTs (see "Auth model" below).

## Services

| Service            | Port  | Responsibility                                                             | DB            |
|--------------------|-------|----------------------------------------------------------------------------|---------------|
| `gateway-service`  | 8000  | Single entry-point: reverse-proxies all API traffic to downstream services | —             |
| `auth-service`     | 8001  | Registration, login, token issuance & refresh, JWKS public key endpoint    | `auth_db`     |
| `user-service`     | 8002  | User profile, native language, onboarding state, premium flag              | `user_db`     |
| `notebook-service` | 8003  | Notebooks (one target language each), owned by a user                      | `notebook_db` |
| `note-service`     | 8004  | Notes inside notebooks: words/expressions, explanations, tags, search      | `note_db`     |
| `ai-service`       | 8005  | Premium AI features: explain, related expressions, category suggestions    | —             |

In compose and Kubernetes, only the gateway port (8000) is exposed to the host/internet.
Downstream service ports are internal to the cluster/Docker network.

### Gateway route table

| Path prefix       | Upstream service  |
|-------------------|-------------------|
| `/auth/**`        | auth-service      |
| `/.well-known/**` | auth-service      |
| `/users/**`       | user-service      |
| `/notebooks/**`   | notebook-service  |
| `/notes/**`       | note-service      |
| `/ai/**`          | ai-service        |

Each service owns its data. No service reaches into another service's database. Cross-service
facts (e.g. "is this user premium?", "does this notebook belong to me?") are resolved over HTTP
or carried in the JWT, never by sharing tables.

## Auth model

`auth-service` holds an **RSA private key** and signs access tokens (RS256, short-lived) and
refresh tokens. Every other service validates access tokens **locally** using the matching
**public key**, which `auth-service` publishes at `GET /.well-known/jwks.json`. This means:

- No service needs the signing secret.
- Token validation requires no network round-trip (the public key is cached).
- Rotating keys is a matter of publishing a new key id (`kid`) in the JWKS set.
- The gateway forwards the `Authorization` header unchanged; JWT validation stays in each
  downstream service.

The access token carries `sub` (user id), `premium` (bool, refreshed at login), and standard
claims. Downstream services read `sub` to scope data and `premium` to gate AI features.

## Layout

```text
.
├── services/
│   ├── gateway-service/    # Reverse-proxy entry point (FastAPI + httpx)
│   ├── auth-service/
│   ├── user-service/
│   ├── notebook-service/
│   ├── note-service/
│   └── ai-service/
├── libs/
│   └── common/            # shared, dependency-light helpers (JWT verify, errors, pagination)
├── frontend/             # Next.js (App Router) + TS + Tailwind + TanStack Query
├── infra/
│   ├── docker/           # Dockerfiles + docker-compose for local dev
│   └── k8s/              # Kubernetes manifests (Deployments, Services, etc.)
└── scripts/
```

Each backend service follows the same internal layering (clean architecture):

```text
app/
├── api/            # FastAPI routers — HTTP only, no business logic
├── core/           # config, security, logging, exceptions
├── domain/         # entities + repository interfaces (no framework imports)
├── infrastructure/ # SQLAlchemy models, repository implementations, migrations
├── schemas/        # Pydantic v2 request/response models
├── services/       # use-cases / application services (business logic)
└── main.py
```

The `domain/` layer depends on nothing outward; `services/` depends on `domain/` interfaces;
`infrastructure/` implements them. Routers and DB are the replaceable edges.

`gateway-service` has no domain, infrastructure, or migration layers — it is a thin
async reverse proxy built with FastAPI + httpx.

## Running locally

```bash
cp .env.example .env            # then edit secrets if you like
docker compose -f infra/docker/docker-compose.yml up --build
```

This brings up Postgres (one container, multiple databases), the gateway, all five services,
and the frontend. The gateway is reachable at `http://localhost:8000`.
The auth-service generates an RSA keypair on first boot if none is mounted.

See `docs/RUNBOOK.md` for migrations, seeding, and per-service dev loops.

## Tests

```bash
# from a service directory (including gateway-service)
pytest
```

Each service ships its own `pytest` suite with an in-memory/SQLite or test-Postgres fixture.
The gateway suite uses a stub `httpx.AsyncBaseTransport` so no upstream services are needed.
