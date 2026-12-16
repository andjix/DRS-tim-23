FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1

# Biblioteke se instaliraju pre koda, da Docker keš ne puca na svaku izmenu koda.
RUN pip install --no-cache-dir pipenv
COPY Pipfile Pipfile.lock ./
RUN pipenv install --system --deploy

COPY . .

EXPOSE 5000
# Jedan worker sa više niti: WebSocket konekcije moraju ostati u istom procesu.
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "50", "wsgi:app"]
