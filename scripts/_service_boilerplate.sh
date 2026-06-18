#!/usr/bin/env bash
# Generates identical boilerplate (Dockerfile, alembic.ini, alembic env, pytest.ini)
# for a service. Usage: _service_boilerplate.sh <service-dir> <port>
set -euo pipefail
SVC="$1"; PORT="$2"
cd "services/$SVC"

cat > Dockerfile << EOF
FROM python:3.13-slim AS base
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

# Install the shared library first (better layer caching).
COPY libs/common /libs/common
RUN pip install --no-cache-dir /libs/common

COPY services/$SVC/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY services/$SVC/ ./
EXPOSE $PORT
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "$PORT"]
EOF

cat > alembic.ini << 'EOF'
[alembic]
script_location = migrations
prepend_sys_path = .
sqlalchemy.url =

[loggers]
keys = root,sqlalchemy,alembic
[handlers]
keys = console
[formatters]
keys = generic
[logger_root]
level = WARNING
handlers = console
qualname =
[logger_sqlalchemy]
level = WARNING
handlers =
qualname = sqlalchemy.engine
[logger_alembic]
level = INFO
handlers =
qualname = alembic
[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic
[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
EOF

cat > pytest.ini << 'EOF'
[pytest]
asyncio_mode = auto
testpaths = tests
EOF

echo "boilerplate written for $SVC ($PORT)"
