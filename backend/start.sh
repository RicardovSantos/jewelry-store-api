#!/bin/sh
set -e

echo "Aguardando banco de dados..."
until python -c "
import os, psycopg
url = os.environ.get('DATABASE_URL','').replace('+psycopg','')
# conecta ao banco 'postgres' (sempre existe) para testar a conexao
base_url = url.rsplit('/', 1)[0] + '/postgres'
try:
    psycopg.connect(base_url, connect_timeout=3).close()
    print('Servidor disponivel.')
except Exception as e:
    print(f'Aguardando: {e}')
    raise SystemExit(1)
"; do sleep 2; done

echo "Criando banco se nao existir..."
python -c "
import os, psycopg
url = os.environ.get('DATABASE_URL','').replace('+psycopg','')
base_url = url.rsplit('/', 1)[0] + '/postgres'
db_name  = url.rsplit('/', 1)[-1]
conn = psycopg.connect(base_url, autocommit=True)
cur = conn.cursor()
cur.execute(\"SELECT 1 FROM pg_database WHERE datname = %s\", (db_name,))
if not cur.fetchone():
    cur.execute(f'CREATE DATABASE {db_name}')
    print(f'Banco {db_name} criado.')
else:
    print(f'Banco {db_name} ja existe.')
conn.close()
"

echo "Rodando migrations..."
alembic upgrade head

echo "Rodando seed (idempotente)..."
python -m app.seed

echo "Iniciando servidor..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
