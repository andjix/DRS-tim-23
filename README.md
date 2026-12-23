# Planinarske staze

Platforma za razmenu planinarskih staza i uspona. Projekat iz predmeta Distribuirani računarski sistemi 2026/2027.

| Komponenta | Tehnologija | Port na računaru |
|---|---|---|
| Client | React + TypeScript (Vite), nginx | 3000 |
| Engine | Python 3.9, Flask (REST i WebSocket) | 5000 |
| Worker | isti kod kao Engine, zasebni procesi (slanje emaila; provera nevremena je u pripremi) | – |
| Database | MySQL 8.4 | 3307 |
| Keš | Redis 8 | 6379 |

Potreban je samo Docker sa docker compose dodatkom.

## Podešavanje (`.env`)

Kopirati `.env.example` u `.env` i upisati svoje vrednosti. `.env` se ne stavlja na GitHub.

- U lozinkama za MySQL i Redis koristiti samo slova i brojeve, jer ulaze u adresu baze.
- MySQL pamti lozinke iz prvog pokretanja. Kasnija promena u `.env` ne menja lozinku u postojećoj bazi.
- Za pravo slanje emaila upisati Gmail adresu (`MAIL_USERNAME`) i njen app password (`MAIL_PASSWORD`). Bez toga staviti `MAIL_BACKEND=console`, pa se email samo upisuje u log workera.

## Pokretanje na jednom računaru

```bash
docker compose up -d --build
docker compose exec engine flask seed   # test podaci, samo prvi put
```

Aplikacija je na http://localhost:3000. Stanje Engine-a, baze i Redis-a: http://localhost:5000/api/health.

**Pažnja:** `flask seed` briše sve podatke iz baze, pa upisuje test podatke.

Gašenje: `docker compose down`. Podaci ostaju sačuvani. `docker compose down -v` briše i bazu i slike.

### Test nalozi

Lozinka za sve je `Planina123`.

| Email | Uloga |
|---|---|
| `admin@staze.test` | administrator |
| `marko.autor@staze.test` | autor |
| `ana@staze.test` | planinar |

Ove adrese su izmišljene. Za probu pravog emaila registrovati korisnika sa pravom adresom.

## Pokretanje na 3 računara

| Računar | Šta radi | Fajl | Primer IP adrese |
|---|---|---|---|
| A | baza i Redis | `docker-compose.db.yml` | 192.168.1.10 |
| B | Engine i worker | `docker-compose.engine.yml` | 192.168.1.11 |
| C | klijent | `docker-compose.client.yml` | 192.168.1.12 |

```
browser --> C:3000   (stranica)
browser --> B:5000   (REST i WebSocket)
B       --> A:3307   (MySQL)
B       --> A:6379   (Redis, sa lozinkom)
```

### Priprema

1. Sva tri računara povezati na istu mrežu i na svakom preuzeti ovaj repozitorijum.
2. Na svakom pogledati IP adresu: `hostname -I` (Ubuntu, prva adresa) ili `ipconfig` (Windows, „IPv4 Address“).
3. Na svakom kopirati `.env.example` u `.env` i popuniti ga po tabeli. U primerima su adrese iz tabele iznad.

| Promenljiva | A | B | C |
|---|---|---|---|
| `MYSQL_ROOT_PASSWORD` | da | – | – |
| `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD` | da | isto kao na A | – |
| `REDIS_PASSWORD` | da | isto kao na A | – |
| `DB_HOST` | – | `192.168.1.10` (A) | – |
| `SECRET_KEY`, `JWT_SECRET_KEY`, `MAIL_...` | – | da | – |
| `CORS_ORIGINS` | – | `http://localhost:3000,http://192.168.1.12:3000` (C) | – |
| `ENGINE_HOST` | – | – | `192.168.1.11` (B) |

### Pokretanje, redom A, B, C

Ako na računaru već radi obična aplikacija, prvo je ugasiti sa `docker compose down`.

Računar A:

```bash
docker compose -f docker-compose.db.yml up -d --wait
```

Računar B:

```bash
docker compose -f docker-compose.engine.yml up -d --build
docker compose -f docker-compose.engine.yml exec engine flask seed   # test podaci, samo prvi put
```

Računar C:

```bash
docker compose -f docker-compose.client.yml up -d --build
```

Aplikacija je na `http://192.168.1.12:3000` (adresa računara C), sa bilo kog uređaja u mreži.

Gašenje na svakom računaru: ista komanda sa `down`, npr. `docker compose -f docker-compose.db.yml down`.

### Ako nešto ne radi

Prvo otvoriti `http://192.168.1.11:5000/api/health` (računar B). Odgovor pokazuje da li Engine vidi bazu i Redis.

| Problem | Uzrok i rešenje |
|---|---|
| `set DB_HOST in .env` ili slična poruka pri pokretanju | u `.env` nedostaje ta promenljiva |
| Engine se stalno ponovo pokreće | ne može do baze: proveriti `DB_HOST`, lozinke i da li A radi. Log: `docker compose -f docker-compose.engine.yml logs engine` |
| `"redis": false` | `REDIS_PASSWORD` nije isti na A i B |
| Stranica se otvara, ali nema staza | `CORS_ORIGINS` na B nema adresu računara C, ili je na C pogrešan `ENGINE_HOST` |
| Promenjena IP adresa | ispraviti `.env`, pa ponovo pokrenuti `up -d --build` na tom računaru |
| Računari se ne vide | firewall blokira port (na Windows-u dozvoliti 3307, 6379, 5000 ili 3000), ili mreža ne dozvoljava vezu između uređaja (tada koristiti hotspot sa telefona) |
