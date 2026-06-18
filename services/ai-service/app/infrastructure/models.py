"""ai-service holds no persistent domain tables in v1.

This module exists so the Alembic env import (`from app.infrastructure import models`)
resolves. If audit logging of AI usage is added later, its ORM model goes here.
"""
