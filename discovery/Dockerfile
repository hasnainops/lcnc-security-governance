FROM python:3.13-slim

WORKDIR /app

COPY requirements.lock.txt .

RUN pip install --no-cache-dir --only-binary=:all: --require-hashes -r requirements.lock.txt

RUN groupadd --gid 10001 app \
    && useradd --uid 10001 --gid 10001 --create-home app \
    && install -d -o 10001 -g 10001 -m 0700 /app/status

COPY --chown=10001:10001 appsmith_discovery.py discovery_health.py ./

USER 10001:10001

HEALTHCHECK --interval=30s --timeout=5s --start-period=120s --retries=3 CMD ["python", "/app/discovery_health.py"]

CMD ["python", "appsmith_discovery.py"]
