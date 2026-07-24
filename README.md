# RailCheck

Crowdsourced live status board for Nigerian payment rails. See
`docs/project-scope.txt` for the full problem statement and plan.

## Run it

```
docker compose up --build
```

Then visit http://localhost:8000. `docker compose down -v` tears it down
completely, including the database volume.

For a faster inner dev loop (auto-reload, no image rebuild):

```
uv sync
uv run uvicorn app.main:app --reload
```

This needs its own Postgres — see `.env.example` — and the schema applied
with `uv run alembic upgrade head`.

## Design notes

`docs/notes/` has the reasoning behind the schema, the aggregation query,
the service-layer split between the JSON API and the HTML form, and the
Compose setup.
