"""
conftest.py — fixtures e variáveis de ambiente para testes da nova arquitetura (src/).

As variáveis são definidas no nível de módulo (antes da coleta de testes)
porque env.py executa _require() no import, antes que fixtures estejam disponíveis.
"""

import os

# Setar antes de qualquer importação de src.*
os.environ.setdefault("COGNITO_USER_POOL_ID", "sa-east-1_TestPool")
os.environ.setdefault("COGNITO_CLIENT_ID", "test-client-id")
os.environ.setdefault("COGNITO_CLIENT_SECRET", "")
os.environ.setdefault("AWS_REGION", "sa-east-1")
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://test:test@localhost/test")
os.environ.setdefault("STAGE", "test")
os.environ.setdefault("ALLOWED_ORIGINS", "http://localhost:5173")
os.environ.setdefault("FRONTEND_URL", "http://localhost:5173")
os.environ.setdefault("COOKIE_SECURE", "false")
