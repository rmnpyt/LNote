# Runbook

## Run everything (Docker)
```bash
cp .env.example .env
docker compose -f infra/docker/docker-compose.yml up --build
```
The gateway is available at **http://localhost:8000** and reverse-proxies all requests to the
appropriate downstream service. The frontend runs on port 3000. Downstream service ports
(8001–8005) are internal to the Docker network and not published to the host.

Each service runs `alembic upgrade head` on start, so the schema is created automatically.
auth-service generates an RSA keypair on first boot (persisted in the `authkeys` volume).

## Run the gateway on the host
```bash
cd services/gateway-service
python -m venv .venv && source .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements-dev.txt
export GATEWAY_AUTH_SERVICE_URL=http://localhost:8001
export GATEWAY_USER_SERVICE_URL=http://localhost:8002
export GATEWAY_NOTEBOOK_SERVICE_URL=http://localhost:8003
export GATEWAY_NOTE_SERVICE_URL=http://localhost:8004
export GATEWAY_AI_SERVICE_URL=http://localhost:8005
uvicorn app.main:app --reload --port 8000
```

## Run one downstream service on the host
```bash
cd services/note-service
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pip install ../../libs/common
export $(grep '^NOTE_' ../../.env | xargs)   # or set vars manually
alembic upgrade head
uvicorn app.main:app --reload --port 8004
```

## Migrations
```bash
cd services/<svc>
alembic revision --autogenerate -m "describe change"   # generate
alembic upgrade head                                    # apply
alembic downgrade -1                                    # roll back one
```

## Tests
```bash
cd services/<svc>   # also works for gateway-service
pip install -r requirements-dev.txt
# downstream services only:
pip install ../../libs/common
pytest
```

## Smoke test the API (all via gateway on port 8000)
```bash
# register (also provisions the profile in user-service)
curl -sX POST localhost:8000/auth/register \
  -H 'content-type: application/json' \
  -d '{"email":"me@example.com","password":"supersecret","native_language":"en"}'

# use the returned access_token
TOKEN=...
curl localhost:8000/users/me -H "authorization: Bearer $TOKEN"
curl -sX POST localhost:8000/notebooks -H "authorization: Bearer $TOKEN" \
  -H 'content-type: application/json' \
  -d '{"title":"French","target_language":"fr"}'
```

## Kubernetes
```bash
# build & load images (example with kind)
for s in gateway-service auth-service user-service notebook-service note-service ai-service; do
  docker build -f services/$s/Dockerfile -t langnote/$s:latest .
done
# create the auth signing-key secret (see 20-auth-service.yaml header), then:
kubectl apply -f infra/k8s/
```
The gateway manifest (`infra/k8s/19-gateway-service.yaml`) creates a NodePort service on
port 30800. Point an Ingress or LoadBalancer at `gateway-service:8000` for production.
