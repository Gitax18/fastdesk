# FastDesk

A small support-ticket app that sorts tickets with AI. You describe a problem in plain language, and FastDesk picks the department, category and priority. Sensitive or unclear tickets go to a person.

This is a learning project. It isn't connected to any real HR, payroll or IT system.

## Status

| Part | State |
|---|---|
| Ticket API and database | Done |
| Triage and routing rules | Done, and tried with the real Jev API |
| Knowledge base search (RAG) | Done |
| Department handlers and demo tools | Done |
| Written answers | Done, and tried with the real Grok API. There is no automatic check of what Grok writes yet |
| Web page (React + TypeScript) | Done: a form to send a ticket, a page for each ticket, and history |

## How triage works

1. **Classify.** One request to [Jev](https://docs.typesafe.ai/api/system-one), TypeSafe's decision model, chooses the department, priority and category from fixed lists.
2. **Fall back.** If there is no API key, or the request fails or returns something unexpected, a keyword classifier takes over. `triage_source` shows which one was used.
3. **Route.** Plain Python rules decide what happens next:
   - Sensitive words such as "phishing" or "hacked": `needs_human`, high priority
   - Unclear ticket, or confidence below 0.6: `needs_human`, with a question for the user
   - Anything else: its department's handler replies

The departments are `it`, `hr`, `finance` and `facilities`.

## How knowledge base search works

Each department has two short documents in `backend/knowledge/`. Every policy in them is made up.

1. **Load.** The first time the API starts, the documents are split into passages of up to 500 characters. A small model turns each passage into a vector, stored in Postgres with pgvector. The model runs on your computer, so this needs no API key.
2. **Search.** A search looks only at one department's passages and returns the best three. Passages scoring below `RETRIEVAL_MIN_SCORE` are dropped, because no answer is better than an unrelated one.
3. **Fall back.** If the model can't run, Postgres keyword search is used instead.

After editing a document, reload them all from `backend` with `uv run python -m app.rag.ingest`.

`finance/expense-faq.md` ends with a planted instruction aimed at AI assistants. It is there to test that written answers ignore it.

## How a ticket gets its reply

All four departments run the same steps, each with its own instructions, documents and demo tool.

1. **Search** the department's documents for the best passages.
2. **Run a demo tool** if the ticket calls for one. Plain Python rules pick the tool, never the AI, and only tools on a fixed list can run.
3. **Write the reply.** xAI's Grok is told to answer using only those passages, and to treat ticket and document text as data, not instructions. Grok never sees the tool result, because in testing it presented the demo data as real. The page shows it in its own "Simulated" box.
4. **Fall back.** If Grok isn't set up or fails, the reply shows the best passage instead.

| Department | Demo tool | Runs when the ticket has |
|---|---|---|
| `it` | Service status | VPN, email, Wi-Fi, SSO or printer |
| `hr` | Leave balance | An employee ID, such as `EMP-1001` |
| `finance` | Reimbursement status | A claim ID, such as `RMB-1002` |
| `facilities` | Repair request | A repair, power, cleaning or air conditioning problem |

Every tool result is made up and starts with `[DEMO]`.

`resolved` means Grok wrote a suggested answer, not that the problem was fixed. A ticket becomes `needs_human` if the reply is a fallback, the tool found no record, or there was nothing to base an answer on.

## The web page

- **New ticket** (`#/`): enter a title and the problem, and see which departments there are.
- **Ticket** (`#/tickets/7`): opens after sending. It shows the department, the answer, the details, the documents used and any simulated result.
- **History** (`#/tickets`): recent tickets. Click one to open its page.


If a ticket needs a person, its page has a button to edit it and send it again as a new ticket.

## Staff dashboard

The people who answer tickets have their own site at http://localhost:5173/staff. The main site doesn't link to it. Staff sign in with one shared password, see the tickets waiting for a person (most urgent first) and write a reply. Replying marks the ticket as resolved, and the reply appears on that ticket's page.

- Set `STAFF_PASSWORD` in `.env` and restart the API. Without it, the dashboard stays off.
- The API checks the session on every staff request. A session lasts up to 8 hours, and restarting the API signs everyone out.
- After five wrong passwords in a minute, sign-in is blocked for everyone until a minute has passed.

**Only the dashboard is protected.** History and the ticket pages are open to anyone who can reach the app, so add sign-in for users before putting real tickets in it.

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

Open http://localhost:5173 to send a ticket, or http://localhost:8000/docs to try the API directly. It works without API keys by using the keyword classifier and the fallback replies. For the full version, add these to `.env`:

| Setting | Purpose |
|---|---|
| `TYPESAFE_API_KEY` | Sort tickets with Jev |
| `XAI_API_KEY` | Write replies with Grok |
| `LLM_MODEL` | Which Grok model to use (default `grok-4.20-0309-non-reasoning`, one of the cheapest in December 2026) |
| `STAFF_PASSWORD` | Turn on the staff dashboard |
| `LLM_TIMEOUT_SECONDS` | How long to wait for Grok per try (default 30, with one retry) |

With these keys, ticket text is sent to TypeSafe and xAI, so don't put passwords or personal data in tickets.

## API

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/tickets` | Create and triage a ticket |
| `GET` | `/tickets?limit=50` | List tickets, newest first (up to 100) |
| `GET` | `/tickets/{id}` | Get one ticket |
| `POST` | `/staff/login` | Get a staff session with the password |
| `POST` | `/staff/logout` | End the session |
| `GET` | `/staff/tickets` | Staff only: the queue, with `status` and `department` filters |
| `POST` | `/staff/tickets/{id}/reply` | Staff only: reply and resolve |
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

Tests never call the real Jev or Grok APIs or load the search model. Database tests use a separate `fastdesk_test` database and are skipped if Postgres isn't running.

## Built with

Python 3.12, FastAPI, SQLAlchemy, PostgreSQL 16 with pgvector, Jev, Grok through LangChain, FastEmbed, React, TypeScript, Vite and Tailwind CSS.

## Timeline

- **25 November 2026:** planning started
- **16 December 2026:** plan revised
- **29 December 2026:** coding started, with the ticket API, triage and web page
- **30 December 2026:** knowledge base and search, demo tools and written answers
