# 🎉 Moja Slavica

Planer dečijih rođendana i proslava za Srbiju: prostori i igraonice, animatori,
ketering, torte i fotografi — sve na jednom mestu, sa pametnim preporukama i
graditeljem slavlja korak po korak.

## Arhitektura

```
moja-slavice/
├── backend/            FastAPI + SQLAlchemy (PostgreSQL)
│   ├── app/
│   │   ├── main.py             ulazna tačka API-ja
│   │   ├── models.py           User, Vendor, Party
│   │   ├── schemas.py          Pydantic šeme
│   │   ├── auth.py             JWT autentifikacija (PBKDF2 lozinke)
│   │   ├── recommendations.py  sistem preporuka (bodovanje)
│   │   ├── seed.py             početni ponuđači iz Srbije
│   │   └── routers/            auth, vendors, parties, recommendations
│   └── crawlers/       crawleri koji pune i osvežavaju bazu ponuđača
│       ├── base.py             zajednička infrastruktura + upsert/deaktivacija
│       ├── igraonice.py        šablon za direktorijume igraonica
│       ├── animatori.py        šablon za kataloge animatora
│       ├── json_feed.py        uvoz iz JSON izvora/partnera
│       └── run.py              CLI: python -m crawlers.run …
├── frontend/           React + Vite + TypeScript + Mantine (UI na srpskom)
└── docker-compose.yml  PostgreSQL 16
```

Jedan model `Vendor` pokriva svih pet kategorija (`venue`, `entertainer`,
`caterer`, `cake_shop`, `photographer`); crawleri označavaju ponuđače koji su
nestali iz izvora kao neaktivne, pa baza uvek odražava aktivnu ponudu.

## Pokretanje

### 1. Baza (PostgreSQL)

```bash
docker compose up -d db
```

### 2. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

API dokumentacija: http://localhost:8000/docs

Pri prvom pokretanju baza se automatski popuni početnim ponuđačima
(isključite sa `MOJA_SLAVICA_SEED_ON_STARTUP=false`). Konekciju menjate kroz
`MOJA_SLAVICA_DATABASE_URL`, tajni ključ kroz `MOJA_SLAVICA_SECRET_KEY`.

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

Aplikacija: http://localhost:5173 (dev server proksira `/api` na backend).

### 4. Crawleri

```bash
cd backend
python -m crawlers.run --source json --json-path crawlers/fixtures/primer_ponudjaci.json
python -m crawlers.run --all   # HTML crawleri (prvo podesite URL-ove i selektore!)
```

HTML crawleri (`igraonice.py`, `animatori.py`) su šabloni: URL-ovi pokazuju na
`example.rs`, a CSS selektori su izdvojeni na vrhu datoteke — pre upotrebe ih
prilagodite stvarnom izvoru i proverite robots.txt i uslove korišćenja.

## Funkcionalnosti

- **Korisnički nalozi** — registracija/prijava (JWT), svako slavlje pripada korisniku
- **Katalog ponuđača** — CRUD, filtriranje po kategoriji, gradu, ceni i pretrazi
- **Graditelj slavlja** — korak po korak: osnovno → prostor → animator → hrana → torta → fotograf → pregled sa procenom troškova
- **Preporuke** — bodovanje po gradu, budžetu (raspodela po kategorijama), oceni, uzrastu, kapacitetu i temi
- **Crawleri** — pune bazu i automatski deaktiviraju ponuđače koji više nisu u izvoru
