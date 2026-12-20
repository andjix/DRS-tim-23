# Dnevnik učenja

## 2026-12-20 – Sređivanje kostura projekta po specifikaciji

### Šta je urađeno
- **Engine**
  - `engine/Pipfile` i `Pipfile.lock`: dodati `flask-sock`, `flask-jwt-extended` i `requests`. Lock je napravljen na Python-u 3.9, pa su izabrane verzije koje rade na 3.9 (npr. `flask-jwt-extended 4.7.1`, `requests 2.32.5`).
  - `engine/app/config.py`: sva podešavanja dolaze iz env promenljivih. Obavezne (`SECRET_KEY`, `JWT_SECRET_KEY`, `DATABASE_URL`, `REDIS_URL`) daju jasnu grešku ako fale. Brojevi iz odluka tima (blokada prijave, TTL-ovi, circuit breaker, pragovi nevremena) imaju podrazumevane vrednosti.
  - `engine/app/extensions.py`: dodati `jwt = JWTManager()` i `sock = Sock()`.
  - `engine/app/__init__.py`: `create_app()` povezuje JWT i WebSocket; sve greške (404, 405, 500...) vraćaju se kao JSON `{"error": "..."}`.
  - Folder `app/api/` preimenovan u `app/routes/`; napravljeni prazni paketi `services/`, `cache/`, `workers/`, `websocket/`, `validation/`.
  - `engine/wsgi.py` ima `main()` i `if __name__ == "__main__":` za pokretanje iz PyCharm-a.
  - Novi `engine/worker.py`: ulazna tačka worker kontejnera (provera nevremena; za sada samo petlja).
  - Novi `engine/.env.example`: podešavanja za pokretanje Engine-a bez Docker-a.
  - Kod je usklađen sa pravilima vežbi: type hints, docstring ispod svake funkcije i klase, komentari na engleskom, ruta `route("/health", methods=["GET"])`.
- **Docker**: `docker-compose.yml` ima novi servis `worker`, volume `uploads` za slike i otvoren Redis port 6379; `.env.example` ima `JWT_SECRET_KEY` i Mailtrap podešavanja; `uploads/` je u `.gitignore`.
- **Client**: `vite.config.ts` čita `.env` iz korena (`envDir: '..'`); dodat `react-router-dom`; struktura `pages/`, `components/`, `context/`, `types/`; `api/client.ts` je zajednički `fetch` koji dodaje JWT.

### Kako radi
Pokretanje u Docker-u: `docker compose up --build` diže pet kontejnera:
`db (MySQL) → redis → engine (gunicorn + Flask) → worker (python worker.py) → client (nginx)`.

`engine` i `worker` koriste istu sliku i iste env promenljive (u compose-u je to zajednički blok `x-engine-env`), samo im je komanda drugačija:
```yaml
worker:
  build: ./engine
  command: ["python", "worker.py"]
  environment: *engine-env
```

Worker je petlja koja se nikad ne ruši zbog jednog neuspelog ciklusa:
```python
while True:
    try:
        with app.app_context():
            run_storm_check()
    except Exception as e:
        logger.exception("Storm check failed: %s", e)
    time.sleep(interval)
```

Na klijentu svaki poziv ka Engine-u ide kroz `apiFetch`, koji dodaje `Authorization: Bearer <token>` i grešku iz JSON-a pretvara u `ApiError`.

Pokretanje bez Docker-a (za rad u PyCharm-u):
1. `docker compose up db redis` (baza na 3307, Redis na 6379)
2. `cp engine/.env.example engine/.env` (Pipenv sam čita `.env` pored `Pipfile`-a)
3. `cd engine && pipenv install && pipenv run python wsgi.py`
4. `cd client && npm install && npm run dev`

### Zašto ovako
- **Worker kao poseban kontejner**, a ne nit u Engine-u: specifikacija traži zaseban proces za proveru nevremena, a Docker best practice sa vežbi je „jedan proces po kontejneru“. Ista slika kao engine jer worker koristi iste modele, keš i circuit breaker.
- **Podrazumevane vrednosti u `config.py`**: odluka tima je da brojevi nisu u kodu nego u konfiguraciji; tako se prag vetra ili TTL menja bez izmene koda (O iz SOLID-a).
- **`flask-sock`** je sa vežbe 6. **`flask-jwt-extended`** i **`requests`** nisu sa vežbi: prvi je najjednostavniji standardni način za JWT u Flask-u (dekorator `@jwt_required()`, provera crne liste), drugi je standardna biblioteka za HTTP pozive ka Open-Meteo i ima timeout.
- **`envDir: '..'`**: Vite inače čita `.env` samo iz `client/`, pa bi u `npm run dev` adresa Engine-a bila prazna. Ovako i Docker i lokalni rad koriste isti `.env`.
- **`react-router-dom`**: potreban za više stranica (staza, profil, admin); nginx je već podešen da nepoznate putanje vraća `index.html`.

### Veza sa specifikacijom i predmetom
- Pokriva osnovu za: Docker (sve komponente, 10 poena), procese (worker, 5 poena), Redis (14 poena) i WebSocket.
- Pojmovi: REST (JSON greške sa statusnim kodom), Docker compose i volume-i, odvojen proces (worker), konfiguracija kroz env promenljive.
- SOLID: S – rute, servisi, keš i worker su u odvojenim folderima; O – pragovi u konfiguraciji.

### Pitanja za odbranu
1. **Zašto worker nije deo Engine-a?** Da periodična provera ne zavisi od HTTP zahteva i ne blokira ih; poseban proces u posebnom kontejneru, kako specifikacija i vežbe (jedan proces po kontejneru) traže.
2. **Kako engine i worker dele stanje ako ne dele memoriju?** Kroz bazu i Redis (keš prognoze, stanje circuit breaker-a, pub/sub za WebSocket događaje).
3. **Zašto gunicorn ima 1 worker i 50 niti?** WebSocket konekcija mora da ostane u istom procesu; niti omogućavaju više istovremenih konekcija u tom jednom procesu.
