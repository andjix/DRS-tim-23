FROM python:3.9-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

# Biblioteke se instaliraju pre koda, da Docker keš ne puca na svaku izmenu koda.
RUN pip install --no-cache-dir pipenv
COPY Pipfile Pipfile.lock ./
RUN pipenv install --system --deploy

COPY . .

EXPOSE 5000
# Jedan worker sa više niti: WebSocket konekcije moraju ostati u istom procesu.
# Migrations run first, so every computer has the same tables. "exec" makes gunicorn the main process.
CMD ["sh", "-c", "flask db upgrade && exec gunicorn --bind 0.0.0.0:5000 --workers 1 --threads 50 wsgi:app"]
