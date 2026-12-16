# Planinarske staze

Projekat iz predmeta Distribuirani računarski sistemi 2026/2027.

| Komponenta | Tehnologija | Adresa |
|---|---|---|
| Client | React + TypeScript (Vite), nginx | http://localhost:3000 |
| Engine | Python 3.12, Flask | http://localhost:5000 |
| Database | MySQL 8.4 | localhost:3307 |
| Keš | Redis 8 | samo unutar Docker mreže |

## Pokretanje

1. Pokrenuti Docker Desktop.
2. Kopirati `.env.example` u `.env` i upisati lozinke.
3. U korenu projekta: `docker compose up --build`
4. Otvoriti http://localhost:3000

Gašenje: `docker compose down`. Podaci u bazi ostaju sačuvani.
`docker compose down -v` briše i podatke.
