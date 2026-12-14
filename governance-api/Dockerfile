FROM python@sha256:d7b6a37ac99f6b70421289ab39653d5afa3442dbf8da38fe9da1faed005561d8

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
