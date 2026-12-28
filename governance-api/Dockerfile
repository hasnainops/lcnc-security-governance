FROM python@sha256:df4a11766eb1fc814c2c6ee97f40f2b1344721187b8ba625cd4339577823c1c3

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
