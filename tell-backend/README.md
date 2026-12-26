# tell-backend

FastAPI API for TELL: SQLModel ORM + Alembic migrations, Google sign-in, and the LLM features
(LangChain prompts run through a LangGraph pipeline). Managed with **uv**; run every command from this folder.

```bash
uv sync                    # install (creates .venv)
cp .env.example .env       # configure (see "Configuration")
uv run tell-backend        # alembic upgrade head, then uvicorn --reload on :8000
```

API docs: http://localhost:8000/docs (Swagger) · http://localhost:8000/redoc

## Commands

| Task | Command |
|---|---|
| Run (migrations + reload) | `uv run tell-backend` |
| Run without migrating / other port | `uv run uvicorn tell_backend.main:app --reload --port 8001` |
| Live AI checks | `TELL_LIVE_PROVIDER=vllm uv run pytest tests_live -v` (real model, ~1 min; see the root README) |
| Unit tests | `uv run pytest` · one file `uv run pytest tests/test_api.py` · one test `uv run pytest -k song` · verbose `-v` · stop at first failure `-x` |
| Lint | `uv run ruff check src tests` (auto-fix: `--fix`) |
| Format | `uv run ruff format src tests` (check only: `--check`) |
| Type check | `uv run mypy` |
| Add a dependency | `uv add <pkg>` · dev only: `uv add --dev <pkg>` · remove: `uv remove <pkg>` |
| Upgrade dependencies | `uv lock --upgrade && uv sync` |
| Python shell with the app's settings | `uv run python` then `from tell_backend.core.config import settings` |

Tests use a temporary SQLite DB (migrated with Alembic), the fake LLM and no Google sign-in, whatever is in `.env`,
so they never touch Neon.

## Configuration

Settings come from environment variables prefixed `TELL_`, or from `.env` (git-ignored; template:
[`.env.example`](.env.example)). Defined in [`core/config.py`](src/tell_backend/core/config.py).

| Variable | Default | What |
|---|---|---|
| `TELL_DATABASE_URL` | `sqlite:///./tell.db` | SQLAlchemy URL. Neon: `postgresql+psycopg://USER:PWD@ep-….neon.tech/neondb?sslmode=require` |
| `TELL_CORS_ORIGINS` | `["http://localhost:5173"]` | JSON list of allowed frontend origins |
| `TELL_LLM_MODE` | `fake` | Default AI for users who haven't picked one in Settings: `fake` (canned answers), `claude`, `openai`, `ollama` |
| `TELL_ANTHROPIC_API_KEY` / `TELL_CLAUDE_MODEL` | empty / `claude-sonnet-5-5` | Claude (Anthropic API); the key turns it on |
| `TELL_OPENAI_API_KEY` / `TELL_OPENAI_URL` / `TELL_OPENAI_MODEL` | empty / `https://api.openai.com/v1` / `gpt-5-mini` | OpenAI or any compatible API |
| `TELL_LLM_URL` / `TELL_LLM_MODEL` / `TELL_LLM_API_KEY` | `http://localhost:11434` / `llama3.1` / empty | Ollama server |
| `TELL_VLLM_URL` / `TELL_VLLM_MODEL` / `TELL_VLLM_API_KEY` | `http://localhost:8001/v1` / empty (= the served model) / empty | vLLM on your GPU (`make vllm`) |
| `TELL_LLM_TIMEOUT` | `180` | Seconds per LLM call |
| `TELL_LLM_MAX_ATTEMPTS` | `2` | Retries when the model returns unusable JSON |
| `TELL_SECRET_KEY` | empty | Encrypts the API keys users paste in Settings; required for that, keep it stable |
| `TELL_GOOGLE_CLIENT_ID` | empty | Google OAuth client ID; empty = sign-in off, everyone is the `local` user |
| `TELL_ALLOWED_EMAILS` | `[]` | JSON list of emails allowed to sign in; empty = any Google account |
| `TELL_ADMIN_EMAILS` | `[]` | JSON list of emails that are always admins (admin page: usage, users, feedback; they can make others admin) |
| `TELL_SESSION_SECRET` | empty | Signs the session cookie: `python3 -c "import secrets; print(secrets.token_urlsafe(48))"` |
| `TELL_COOKIE_SECURE` | `false` | `true` when served over HTTPS |

## Code layout

```
src/tell_backend/
  __init__.py   main(): `uv run tell-backend` entry point (migrate, then uvicorn)
  main.py       FastAPI app: CORS, LLM error handlers, includes api/router.py
  core/         config.py (settings) · security.py (Google token check, session JWT cookie)
  db/           session.py (engine, get_session) · migrate.py (programmatic `alembic upgrade`)
  models/       SQLModel tables: User (app_user), Word, Song, ExamScore
  schemas/      API shapes: …Create (POST body), …Update (PATCH body, all optional), …Read (responses)
  crud/         database access only. OwnedRepository[Model]: get/list/create/update/delete scoped to a user
  services/     business rules: vocab.py (clean entries, verb/adjective forms) · conjugate_de.py (German verbs by rule)
                · adjectives_de.py (German adjectives by rule) · explain_de.py (word breakdowns)
                · srs.py (spaced repetition)
  api/          deps.py (SessionDep, CurrentUser, OwnedWord, OwnedSong) · router.py · routes/<area>.py
  llm/          prompts.py · tasks.py · pipeline.py · client.py (call_llm) · fake.py
  data/         languages, seed.py + seed_more.py + seed_everyday.py (≈1,600 German starters + verb parts),
                seed_world*.py + bulk/ (1,000+ starters each, A1–C1: Spanish, Italian, Portuguese, Swedish, Dutch, French, Russian, Swahili),
                adjectives_de.py (opposites, comparison exceptions), why_de.py (word parts),
                exam layouts
  migrations/   Alembic env.py + versions/
tests/          conftest.py (temp DB + client) · test_api.py · test_auth.py · test_pipeline.py
```

**Request flow:** `routes/*.py` validates the body with a `schemas/` class → gets the user and session from
`api/deps.py` → calls `services/` (rules) or `crud/` (plain data access) → returns a `…Read` schema.
Routes contain no SQL; `crud/` contains no business rules.

### Adding an endpoint, step by step (e.g. a `Note` resource)

1. **Model**: `models/note.py` with `class Note(SQLModel, table=True)` (+ `user_id` FK to `app_user.id`), export it in `models/__init__.py`.
2. **Migration**: `uv run alembic revision --autogenerate -m "add note"` → read the file → `uv run alembic upgrade head`.
3. **Schemas**: `schemas/note.py` with `NoteCreate`, `NoteUpdate` (all fields optional), `NoteRead`.
4. **CRUD**: `crud/note.py`: `notes = OwnedRepository(Note)` (+ any specific query).
5. **Route**: `api/routes/notes.py` (copy `songs.py`), add an `OwnedNote` dependency in `api/deps.py`, include it in `api/router.py`.
6. **Tests**: `tests/test_api.py` + a Bruno folder in `../bruno` (create → get → update → delete).
7. **Frontend**: `tell-frontend/src/lib/api.ts` + `lib/types.ts`.

## Database

### Migrations (Alembic)

Config: [`alembic.ini`](alembic.ini) → scripts in [`src/tell_backend/migrations/`](src/tell_backend/migrations/).
The database URL always comes from `TELL_DATABASE_URL` (i.e. `.env`), so these commands act on **Neon** when
`.env` points there.

| Task | Command |
|---|---|
| Apply all migrations | `uv run alembic upgrade head` |
| New migration after changing a model | `uv run alembic revision --autogenerate -m "add word.example"` |
| Empty migration (data fix, SQL by hand) | `uv run alembic revision -m "fill example"` |
| Undo the last one / go back to a revision | `uv run alembic downgrade -1` / `uv run alembic downgrade <rev>` |
| Where is the DB? / history | `uv run alembic current` / `uv run alembic history --verbose` |
| Print the SQL instead of running it | `uv run alembic upgrade head --sql` |
| Run against another DB once | `TELL_DATABASE_URL=sqlite:///./other.db uv run alembic upgrade head` |

Rules:
- **Always read a generated migration** before applying it. Autogenerate misses renames (it sees drop + add, i.e.
  data loss), and doesn't detect changes to server defaults or enum values.
- Adding a `NOT NULL` column to a table with rows needs a `server_default` (or a two-step migration).
- Never edit a migration that's already applied on Neon; write a new one.
- Commit the migration file together with the model change.
- SQLite uses batch mode (`render_as_batch`), so `ALTER` works locally too.

### Neon

Project `empty-pine-25783381` (AWS Frankfurt), database `neondb`, branch `production`. The `neon` CLI is installed
and signed in (`neon me`).

| Task | Command |
|---|---|
| Connection string (direct, not pooled) | `neon connection-string --project-id empty-pine-25783381` → prefix `postgresql+psycopg://` in `.env` |
| SQL shell | `neon connection-string --project-id empty-pine-25783381 --psql` (needs `sudo apt install postgresql-client`) |
| Branches (copies of the DB) | `neon branches list --project-id empty-pine-25783381` |
| Try a risky migration on a copy | `neon branches create --name try-x --project-id empty-pine-25783381` → `TELL_DATABASE_URL=<its URL with +psycopg> uv run alembic upgrade head` → check → `neon branches delete try-x --project-id empty-pine-25783381` |
| Back to local SQLite | in `.env`, comment the Neon line, uncomment `TELL_DATABASE_URL=sqlite:///./tell.db` |

Good to know:
- Use the **direct** host (no `-pooler` in it): the app keeps its own small pool (`pool_pre_ping` reconnects
  after Neon's scale-to-zero) and Alembic needs a direct connection.
- Free plan: 1 GB storage, scales to zero after 5 min idle (first request ~1 s slower).
- The Neon console's **Tables** and **SQL Editor** are the quickest way to look at data.

## AI pipeline

| Piece | File |
|---|---|
| Prompts (LangChain jinja2 `PromptTemplate`s) | [`llm/prompts.py`](src/tell_backend/llm/prompts.py) |
| Task registry: prompt + validator that cleans the JSON | [`llm/tasks.py`](src/tell_backend/llm/tasks.py) |
| LangGraph `render → generate → parse_validate → (retry)` | [`llm/pipeline.py`](src/tell_backend/llm/pipeline.py) |
| `call_llm`: picks the provider for this request, LangChain `LLM` wrapper | [`llm/client.py`](src/tell_backend/llm/client.py) |
| Providers: Claude, OpenAI, Ollama, vLLM, demo (plain `httpx`, no SDK) | [`llm/providers.py`](src/tell_backend/llm/providers.py) |
| Canned replies for fake mode | [`llm/fake.py`](src/tell_backend/llm/fake.py) |

Code calls `run_task("autofill", text=..., N="German", ...)`. If the reply isn't valid JSON or fails validation,
the graph asks again (up to `TELL_LLM_MAX_ATTEMPTS`) with the error appended. The API answers **502**
(`llm_bad_output`) or **503** (`llm_unavailable`), and the app shows a toast.

**Choosing the AI:** each user picks a provider and a model in Settings (`GET /api/settings`,
`PUT /api/settings/ai`, saved in `app_user.ai_provider/ai_model`; `""` = the defaults above). Keys and URLs come from the
user's own, pasted in Settings (`PUT /api/settings/ai/keys`, stored as encrypted JSON in `app_user.ai_secrets` by
`core/crypto.py` with `TELL_SECRET_KEY`, only returned masked), or else from `.env`. A provider shows as "Not set up"
until one of them has its key (Claude, OpenAI) or URL (Ollama, vLLM). Restart the
backend after editing `.env`. `POST /api/settings/ai/test` sends a tiny prompt and reports the time or the
provider's error ("Claude answered 401: invalid x-api-key").

How the choice reaches the model: routers that call it have `dependencies=[Depends(bind_ai_choice)]`
(`api/deps.py`), which puts the user's choice in a `ContextVar` that `call_llm` reads. That dependency must stay
`async`, see its docstring. A new router that calls the model needs the same line.

**Adding a provider:** a `_call_xxx(prompt, model, json_mode, task) -> str` and a `Provider(...)` entry in
`providers.py`, its settings in `core/config.py`; raise `LLMUnavailableError` with a readable message on failure.

**Verb conjugation:** the tenses for each language live in `VERB_TENSES`
([`data/languages.py`](src/tell_backend/data/languages.py)). German has eight: Präsens, Präteritum, Perfekt,
Plusquamperfekt, Futur I, Konjunktiv I, Konjunktiv II, Imperativ, plus Partizip II and auxiliary.
German verbs of the starter list are conjugated **by rule** in
[`services/conjugate_de.py`](src/tell_backend/services/conjugate_de.py) (instant, exact, no model call), from their
principal parts in `seed.py`; any other verb is conjugated by the model. Hand-edited `pp`, `aux` or `conj` (sent with
`POST`/`PATCH /api/words`) win over generated ones: a new `pp`/`aux` alone rewrites Perfekt and Plusquamperfekt, a
`conj` is kept as is. Use "Regenerate conjugation" in the Deck to redo old verbs.

**Starter list:** [`data/seed.py`](src/tell_backend/data/seed.py) holds compact pipe-separated blocks, one entry a line:
nouns `lvl|art|word|plural|en|fr|sentence`, verbs `lvl|inf|pres3|prät|pp|h/s|en|fr|sentence` (`auf+stehen` marks a
separable prefix, `sich …` a reflexive verb; empty pres3/prät = regular), adjectives and phrases likewise.
`tests/test_conjugate_de.py` conjugates every verb of the list.

**Why a word means what it means:** each entry has a `why` field ("ab (off, away) + holen (to fetch) → to pick up").
[`services/explain_de.py`](src/tell_backend/services/explain_de.py) builds it offline from separable and inseparable
prefixes, suffixes (-ung, -heit, -los, -bar…), compounds with linking letters (Arbeit-s-markt) and present participles,
using only parts whose meaning is known (the starter list + the glossary in
[`data/why_de.py`](src/tell_backend/data/why_de.py)), so it never guesses. Hand-written notes there come first
(idioms, false friends like bekommen). New entries get one on save; `POST /api/words/{id}/explain` falls back to the
model; `POST /api/words/complete-missing` backfills a deck (breakdowns, plus any verb or adjective forms the rules know). Saving a word the deck already has (same spelling, any case,
same article) answers **409** `{"code": "duplicate", "id": …}` so the app can open it.

**German adjectives** get their forms by rule in
[`services/adjectives_de.py`](src/tell_backend/services/adjectives_de.py): comparison with umlauts and irregulars
(alt → älter → am ältesten, gut → besser, dunkel → dunkler, teuer → teurer), the endings before a noun, and the
opposite from [`data/adjectives_de.py`](src/tell_backend/data/adjectives_de.py). Adjectives that aren't compared
(tot, kostenlos, colours) get no comparison, and the flashcard only asks for what its back shows. The model is only
asked for an opposite the table doesn't have.

**Entry types:** a suggestion or auto-fill keeps the type of what was actually proposed: a German infinitive is a verb
even if the model called it a "word" (`looks_like_de_verb` in `llm/tasks.py`).

**Adding an AI feature:** prompt in `prompts.py` → validator + `TASKS` entry in `tasks.py` → canned reply in
`fake.py` → route in `api/routes/ai.py` with request/response schemas in `schemas/ai.py`.

## API

| Area | Endpoints |
|---|---|
| System | `GET /api/health`, `GET /api/meta` |
| Auth | `GET /api/auth/config \| me`, `POST /api/auth/google \| logout` |
| Words | `GET/POST /api/words`, `GET /api/words/changes?since=` (only what changed, for the app's local copy), `GET/PATCH/DELETE /api/words/{id}`, `POST /api/words/{id}/review \| enrich` (`?force=true` regenerates existing forms) |
| Levels | `GET /api/levels/starters`, `POST /api/levels/{lvl}/starters \| generate-words \| generate-idioms` |
| AI | `POST /api/ai/autofill \| suggest-word \| suggest-sentence \| check-sentence \| exercise \| exercise/check \| translate \| lookup \| chat` |
| Progress | `GET /api/progress?days=140` (streak, best, today, the last N days; counts per local day from the `X-Timezone` header, stored in `daily_activity`) |
| Songs | `GET/POST /api/songs`, `GET/PATCH/DELETE /api/songs/{id}`, `POST /api/songs/{id}/key-vocab` |
| Exams | `GET /api/exams/spec`, `POST /api/exams/part \| mark`, `GET /api/exams/scores`, `PUT/DELETE /api/exams/scores/{level}/{module}` |

Conventions: `POST` creates (201), `PATCH` changes only the fields sent, `DELETE` returns 204, someone else's or a
missing id gives 404, invalid bodies 422, not signed in 401. Every endpoint is exercised by [`../bruno`](../bruno/README.md).

**Light on the network:** answers over 1 KB are gzipped (a 1,500-entry deck: 1.07 MB → 196 KB). Each word has
an `updated_at` (set on every change), so the app keeps its deck in the browser and only asks
`/words/changes?since=…` at start-up: an unchanged deck costs a few hundred bytes instead of the whole list. The
starter lists never change while the server runs: they are built once and sent with `Cache-Control` and an
`ETag`, so the browser downloads them once a day at most (304 otherwise).
