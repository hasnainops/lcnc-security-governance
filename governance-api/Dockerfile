FROM python:3.13.18-alpine3.24@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e

WORKDIR /app

COPY requirements.lock.txt .

RUN pip install --no-cache-dir --only-binary=:all: --require-hashes -r requirements.lock.txt

RUN python -m pip uninstall -y pip

RUN apk upgrade --no-cache

RUN addgroup -S -g 10001 app \
    && adduser -S -u 10001 -G app app

COPY --chown=10001:10001 app ./app

USER 10001:10001

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
