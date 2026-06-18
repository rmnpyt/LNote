# Roadmap

v1 deliberately cuts scope to get a clean, runnable system. The items below are the
known gaps, roughly in priority order, and are good next exercises for backend/DevOps depth.

## Security & service-to-service trust
- **Lock down internal endpoints.** `user-service` exposes `PUT /internal/users/{id}` with
  no auth, trusting the cluster network. Add a service-to-service token (a separate audience
  signed by auth-service) or a Kubernetes NetworkPolicy restricting the caller.
- **Refresh-token rotation & revocation.** Refresh tokens are currently stateless. Add a
  store (Redis) of valid refresh JTIs so logout and theft-response can revoke them.
- **Key rotation.** The JWKS endpoint already supports multiple `kid`s; add a rotation job
  that publishes a new key and retires the old one after the access-token TTL.

## Eventing (RabbitMQ / Kafka)
- Registration provisions the profile via a **synchronous HTTP call** to user-service.
  Replace with an outbox in auth-service + a `user.registered` event consumed by
  user-service. This removes the failure coupling and is the natural place to learn
  event-driven patterns. Add `notebook.deleted` → cascade note cleanup as a second event.

## Search
- note-service search uses `ILIKE`. Upgrade to a Postgres `tsvector` column with a GIN index
  and per-target-language text-search configs for ranked full-text search.

## Platform
- **API gateway** — done. `gateway-service` (port 8000) reverse-proxies all external traffic
  to downstream services. Downstream ports are internal-only in compose and k8s.
- TLS termination at the gateway (Let's Encrypt / cert-manager in k8s).
- Distributed tracing (OpenTelemetry) and structured logging with a correlation id.
- Per-service databases on separate instances rather than one shared Postgres.
- CI: run each service's pytest suite + build images on push.
