# Notes API

A small FastAPI + PostgreSQL example used in the Seenode tutorial
"Deploy a GitHub Python App with PostgreSQL, Then Ship an Update".

## Run locally

You need Python 3.12+ and a PostgreSQL database.

```bash
createdb notes
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql://localhost:5432/notes
uvicorn main:app --reload
```

Open <http://127.0.0.1:8000/docs> for the interactive API docs.

```bash
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/notes \
  -H 'content-type: application/json' \
  -d '{"body":"first note"}'
curl http://127.0.0.1:8000/notes
```

## Deploy settings on Seenode

| Setting | Value |
|---|---|
| Service type | Web service |
| Language | Python |
| Build command | `pip install -r requirements.txt` |
| Start command | `uvicorn main:app --host 0.0.0.0 --port 8000` |
| Port | `8000` |
| Environment variable | `DATABASE_URL` (mark it **Secret**) |

Use the private connection URI from the database's **Connection** tab when the
database and web service are in the same workspace. Do not commit `.env`.

## Versions

`main` contains v2, which adds `GET /notes/{note_id}`. The tutorial's first
deploy uses the earlier `Notes API: FastAPI and PostgreSQL` commit (v1).

## Schema note

The demo creates its table on startup with `Base.metadata.create_all()`. That
keeps the first deploy short. For a real app, use a migration tool such as
Alembic so schema changes are versioned and can be reviewed.
