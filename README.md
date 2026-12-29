# FastDesk

A small support-ticket app that sorts tickets with AI. You describe a problem in plain language, and FastDesk picks the department, category and priority. Sensitive or unclear tickets go to a person.

This is a learning project. It isn't connected to any real HR, payroll or IT system.

## Status

| Part | State |
|---|---|
| Ticket API and database | Done |
| Triage and routing rules | Done, but the Jev call is only tested with canned responses so far |
| Knowledge base search (RAG) | Done, but tickets don't use it until written answers are added |
| Department handlers and written answers | Planned |
| Web page (React + TypeScript) | Done: send a ticket, see where it goes, browse history |

## How triage works

1. **Classify.** One request to [Jev](https://docs.typesafe.ai/api/system-one), TypeSafe's decision model, chooses the department, priority and category from fixed lists.
2. **Fall back.** If there is no API key, or the request fails or returns something unexpected, a keyword classifier takes over. `triage_source` shows which one was used.
3. **Route.** Plain Python rules decide what happens next:
   - Sensitive words such as "phishing" or "hacked": `needs_human`, high priority
   - Unclear ticket, or confidence below 0.6: `needs_human`, with a question for the user
   - Anything else: stays `open` for its department

The departments are `it`, `hr`, `finance` and `facilities`.

## How knowledge base search works

Each department has two short documents in `backend/knowledge/`. Every policy in them is made up.

1. **Load.** The first time the API starts, the documents are split into passages of up to 500 characters. A small model turns each passage into a vector, stored in Postgres with pgvector. The model runs on your computer, so this needs no API key.
2. **Search.** A search looks only at one department's passages and returns the best three. Passages scoring below `RETRIEVAL_MIN_SCORE` are dropped, because no answer is better than an unrelated one.
3. **Fall back.** If the model can't run, Postgres keyword search is used instead.

After editing a document, reload them all from `backend` with `uv run python -m app.rag.ingest`.

`finance/expense-faq.md` ends with a planted instruction aimed at AI assistants. It is there to test that written answers ignore it.

## Run it

You need Docker, [uv](https://docs.astral.sh/uv/) and Node.js 22.12 or newer.

```
cp .env.example .env
docker compose up -d --wait
cd backend
uv run uvicorn app.main:app --reload
```

In a second terminal, start the web page:

```
cd frontend
npm install
npm run dev
```

The API downloads the search model (about 64 MB) the first time it starts.

Open http://localhost:5173 to send a ticket, or http://localhost:8000/docs to try the API directly. It works without an API key by using the keyword classifier. To use Jev, set `TYPESAFE_API_KEY` in `.env`; ticket text is then sent to TypeSafe, so don't put passwords or personal data in tickets.

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/tickets` | Create and triage a ticket |
| `GET` | `/tickets?limit=50` | List tickets, newest first (up to 100) |
| `GET` | `/tickets/{id}` | Get one ticket |
| `GET` | `/health` | Check the API and database |

Example body for `POST /tickets`:

```json
{
  "title": "VPN is not connecting",
  "description": "I get an authentication error from home."
}
```

## Tests

```
cd backend
uv run pytest
uv run ruff check .
```

To type-check and build the web page, run `npm run build` in `frontend`.

Tests never call the real Jev API or load the search model. Database tests use a separate `fastdesk_test` database and are skipped if Postgres isn't running.

## Built with

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 16 with pgvector, Jev, FastEmbed, React, TypeScript, Vite and Tailwind CSS.

## Timeline

- **25 November 2026:** planning started
- **16 December 2026:** plan revised
- **29 December 2026:** coding started, with the ticket API, triage and web page
- **30 December 2026:** knowledge base and search
