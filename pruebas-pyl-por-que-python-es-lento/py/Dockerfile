# gl-pyl-py:1 — el servidor de Python: python:3.15.3-slim-trixie + FastAPI + uvicorn + asyncpg. WORKERS procesos, cada uno con
# un pool de POOL conexiones (16: uvicorn no reparte las conexiones por igual entre workers; con 8+8 un worker se quedaba corto).
FROM python:3.15.3-slim-trixie
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --root-user-action=ignore -r requirements.txt
COPY trabajo.py servidor.py ./
ENV WORKERS=2 POOL=16
ENTRYPOINT ["sh", "-c", "exec uvicorn servidor:app --host 0.0.0.0 --port 8080 --log-level warning --no-access-log --workers $WORKERS"]
