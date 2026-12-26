# TELL

The Educative Language Learner. I started it because I wanted one place to learn German with flashcards, writing
practice and an AI that corrects me, instead of jumping between five apps. It grew from there, and now it teaches
nine languages: German, Spanish, Italian, Portuguese, Swedish, Dutch, French, Russian and Swahili. The interface
itself is in English, French, German or Italian.

What's in it:

- **Words / Deck / Cards**: you build your own deck (the AI fills in the article, plural, forms and examples) and
  review it with flashcards. Every language comes with 1000+ starter words from A1 to C1 that you can add in one
  click from Levels.
- **Lessons**: short lessons per level with exercises and a final test graded out of 20, plus grammar tables.
- **Write / Practice / Trad**: write sentences with a word, translate, get corrected.
- **Talk**: chat with Lena, a native speaker who adapts to your level and gently corrects you. Tap any word to see
  its card or add it.
- **Songs**: paste lyrics, get them translated line by line, tap words to learn them.
- **Tests**: mock exams (Goethe style for German).
- A streak and a progress page, because I needed something to make me come back every day.

Every word and example sentence can be read aloud with the speaker icon (it uses your system's voices).

## The code

- `tell-backend/`: FastAPI, SQLModel + Alembic, LangChain/LangGraph for the AI part. Managed with uv. See its
  [README](tell-backend/README.md).
- `tell-frontend/`: React + Vite + TypeScript. Managed with npm. See its [README](tell-frontend/README.md).
- `bruno/`: every API call as a Bruno collection, also run as API tests.
- `Makefile`: all the commands. `make help` lists them.

The database is Postgres on Neon. SQLite works too if you want to stay offline.

## Setup

You need [uv](https://docs.astral.sh/uv/), Node 22 (`nvm install 22`) and make.

```bash
make install
cp tell-backend/.env.example tell-backend/.env   # then fill in the database, the AI and Google sign-in
```

Playwright's Chromium also needs some system libraries the first time (Ubuntu/WSL):

```bash
cd tell-frontend && sudo env "PATH=$PATH" npx playwright install-deps chromium
```

## Running it

In VS Code I just press <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd>: it opens a backend and a frontend terminal
side by side (task defined in `.vscode/tasks.json`). Otherwise:

```bash
make dev     # both, Ctrl+C stops both
make back    # backend only -> http://localhost:8000/docs
make front   # frontend only -> http://localhost:5173
```

## Database

`TELL_DATABASE_URL` in `tell-backend/.env` points to Neon (use the direct URL, not the pooled one). Comment it and
uncomment the SQLite line to work offline.

```bash
make db-upgrade                          # apply migrations (the backend also does it when it starts)
make db-revision m="add word.example"    # after changing models/, then READ the generated file
make db-downgrade                        # undo the last one
make db-current / make db-history
```

More details in [tell-backend/README.md](tell-backend/README.md#database).

## Tests

`make check` runs everything before a commit: ruff, oxlint, prettier, mypy, tsc, pytest, Vitest, Bruno and
Playwright. None of it touches the real database or the dev servers, the tests start their own backend with a temp
SQLite and a fake AI.

The fake AI only proves the plumbing. To see how a real model behaves, `make test-ai` sends about 35 real requests
(PROVIDER=claude, vllm...) and checks the answers like a learner would: right base form and article, the buddy
answers instead of repeating you, a correct sentence isn't "corrected", and so on. Run it after touching a prompt.
One random failure is the model being a model, the same failure every time is a bug.

Whatever the models got wrong and could be caught without AI is fixed by plain rules (genders from suffixes, verb
tables rebuilt from their principal parts, haben vs sein, ein -> einen after haben...). Those are tested in
[`tests/test_ai_guards.py`](tell-backend/tests/test_ai_guards.py).

## The AI

You choose the AI in Settings: Claude, OpenAI (or anything with an OpenAI-compatible API, like Gemini, Groq,
OpenRouter), Ollama, vLLM on your own GPU, or Demo (canned answers). The "Test" button tells you right away if it
works. Each user can also paste their own key, it's stored encrypted with `TELL_SECRET_KEY` and only shown masked.

For a provider to show up, set it in `tell-backend/.env` and restart the backend:

| Provider | In `.env` |
|---|---|
| Claude | `TELL_ANTHROPIC_API_KEY` (console.anthropic.com, paid per use) |
| OpenAI & co | `TELL_OPENAI_API_KEY`, and `TELL_OPENAI_URL` for another compatible API |
| Ollama | `TELL_LLM_URL`, `TELL_LLM_MODEL` |
| vLLM | nothing, it expects `http://localhost:8001/v1` |

### Local model (vLLM)

This is what I use day to day: free, private, works offline. It runs fine on my 8 GB laptop GPU in WSL2, no CUDA
install needed.

```bash
make vllm-install   # once, its own virtualenv in ~/vllm-env (a few GB)
make vllm           # serves Qwen/Qwen3-4B-AWQ on :8001 (≈2.7 GB download the first time)
```

No sudo needed: WSL has no C compiler by default, so the install uses Zig's (`ziglang`) for the kernels vLLM compiles
at start. It takes ~40 s to start, then answers in 1-3 s. Thinking mode is off, it's 10x faster and not worse on
these short tasks.

Be honest with yourself about a 4B model though: German is decent, French is shaky, and it misses some mistakes
(some case errors in Talk, unfinished sentences). Claude or GPT are clearly better. Another model:
`make vllm VLLM_MODEL=Qwen/Qwen2.5-7B-Instruct-AWQ`. Out of GPU memory: lower `VLLM_ARGS`, e.g.
`--max-model-len 4096 --gpu-memory-utilization 0.8 --enforce-eager`.

## Config

The main variables of `tell-backend/.env` (full list in [`.env.example`](tell-backend/.env.example), and never
commit `.env`):

- `TELL_DATABASE_URL`: Neon (`postgresql+psycopg://...?sslmode=require`) or `sqlite:///./tell.db`
- `TELL_LLM_MODE`: the default AI (`fake`, `claude`, `openai`, `ollama`, `vllm`)
- the provider keys and URLs from the table above
- `TELL_GOOGLE_CLIENT_ID`, `TELL_SESSION_SECRET`, `TELL_ALLOWED_EMAILS`: Google sign-in. No client id means no
  accounts, just one local user.
- `TELL_ADMIN_EMAILS`: who sees the admin page (users, visits, feedback)

## Google sign-in

Off by default. To turn it on:

1. Google Cloud Console → APIs & Services → OAuth consent screen: External, add yourself as a test user.
2. Credentials → OAuth client ID → Web application. Authorized JavaScript origins: `http://localhost:5173` and
   `http://localhost`. No redirect URI.
3. In `.env`: `TELL_GOOGLE_CLIENT_ID` (it's not a secret), `TELL_ALLOWED_EMAILS=["you@gmail.com"]` and
   `TELL_SESSION_SECRET`.
4. Restart the backend and open http://localhost:5173 (not 127.0.0.1, Google refuses it).

The first Google account that signs in gets everything the local user made before.

## Deploying

Everything goes in one Docker image (the backend serves the built React app), deployed on Google Cloud Run with the
database on Neon's free plan. Cloud Run scales to zero, so for one or a few users it's basically free. The only
downside is a 2-4 s wake-up after ~15 min idle.

Once:

```bash
gcloud auth login
gcloud projects create tell-$RANDOM --set-as-default
gcloud billing projects link $(gcloud config get project) --billing-account=$(gcloud billing accounts list --format='value(name)' --limit=1)
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
```

Then, every time:

```bash
make deploy
```

It refuses to deploy without Google sign-in (otherwise anyone with the link uses your deck). The script
([`scripts/deploy.py`](tell-backend/scripts/deploy.py)) reads `.env`, puts the secrets in Google Secret Manager (a
new version only when a value changed) and the rest as plain settings, so `.env` stays the only place I edit. It
also keeps only the 5 newest images. `TELL_SESSION_SECRET` and `TELL_SECRET_KEY` must never change, or sessions and
saved keys break.

After the first deploy, add the `https://tell-....run.app` address to the OAuth client's JavaScript origins.

Other bits:

- `make firebase` (once) gives the nicer address https://tell-language-learner.web.app. Firebase Hosting just
  forwards to Cloud Run (see `firebase.json`). It only passes the cookie named `__session` and cuts requests after
  60 s.
- `make domain` maps your own domain and prints the DNS records to add at your registrar (verify the domain first
  with `gcloud domains verify`). Don't forget to add it to the OAuth origins too.
- The deployed app can't reach the vLLM on my PC. Online, I use a Gemini key through the OpenAI option (URL
  `https://generativelanguage.googleapis.com/v1beta/openai/`, free key from aistudio.google.com). A Cloudflare
  tunnel to the local vLLM also works while the PC is on.
- Example sentences are translated once and stored for everyone. `make translate-starters GO=1 AI=vllm` does all
  the starter sentences in advance (it can be stopped and resumed).

## License

MIT, see [LICENSE](LICENSE).
