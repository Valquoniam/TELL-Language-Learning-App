# TELL-Language-Learning-App
TELL - The Educative Language Learner is a LLM-powered translation app used for learning purposes. It contains many features, such as flashcard building, level-based translation exercises, mock exams, song study, ...

Port of the *Wortschatz* single-file prototype to a **Python backend** (FastAPI + LangChain + LangGraph) and a
**React frontend** (Vite + TypeScript), with a Postgres database on Neon.

| Folder | What | Tooling | Details |
|---|---|---|---|
| [`tell-backend/`](tell-backend/) | FastAPI API, SQLModel + Alembic, prompts, LangGraph pipeline | uv · ruff · mypy · pytest | [README](tell-backend/README.md) |
| [`tell-frontend/`](tell-frontend/) | React app: 10 tabs and Settings | npm · oxlint · tsc · Vitest · Playwright | [README](tell-frontend/README.md) |
| [`bruno/`](bruno/) | Every API call as a Bruno collection + automatic runner | npm · Bruno CLI | [README](bruno/README.md) |
| [`Makefile`](Makefile) | One entry point for every command below | make | `make help` |

**Other languages:** Spanish, Italian, Portuguese (European), Swedish, Dutch, French, Russian and Swahili each come
with over 1,000 starter entries from A1 to C1 (nouns with article and plural, verbs, adjectives, idioms and
constructions), with English, French, German and Italian translations, for every user, also in **Levels**. Russian nouns
show their gender (m, f, n, or pl for plural-only nouns) instead of an article, verbs their aspect partner, and cards how
a word reads in Latin letters. Swahili nouns show their noun class (ki-vi, m-wa, ji-ma, n…) with their plural, and
adjectives that agree are given as a stem (-zuri).

**German content built in:** about 1,600 starter entries from A1 to C1, the vocabulary of everyday life (720 nouns
with article and plural, 420 verbs, 250 adjectives, 90 small words such as heute, mit, warum, 65 idioms and 65 phrases
and sentence constructions), one click away in **Levels → Add every level**. Their verbs come with eight tenses
computed by rule (Präsens to Imperativ, Konjunktiv I and II included), Partizip II and auxiliary; adjectives with
their comparison (alt → älter → am ältesten), endings and opposite; all editable by hand from the Deck ("Edit forms")
or the Words form. A flashcard only asks for what its back shows. Each entry can say **why it means what it means**
("ab (off, away) + holen (to fetch) → to pick up", where an idiom comes from), and the Deck links each word to its
**family** (abholen → nachholen, wiederholen). Adding a word you already have says so and opens the existing card.

**Daily progress:** the flame in the header is your streak (days in a row with something done: cards reviewed, words
added, a sentence written, a message to your buddy); it turns gold once today counts. It opens a Progress page with
today's numbers (cards reviewed and the share answered right, words added and learned, sentences written, translations
practised, messages), a calendar of the last 20 weeks (tap a day to see its numbers) and a 30-day chart. Days are your
local days: the app sends its time zone, so a review at 23:30 counts for that evening.

**Talking buddy (Talk tab):** chat with Lena, a friendly native speaker who answers in the language at the level you
pick (A1 to C1), on any topic or one you choose. Write or speak (microphone, in Chrome, Edge and Safari); she can read
her answers aloud, each one has its translation, and your mistakes get a gentle correction. Tap any word of the
conversation: if your deck has it, even as another form (ging → gehen, Hunde → Hund, leersten → leer), its card opens
right away; otherwise the AI makes its card, which you add to your deck in one tap. Words you already know are
underlined.

---

## First-time setup

Needs [uv](https://docs.astral.sh/uv/), Node.js 22 (`nvm install 22`) and make.

```bash
make install                                         # uv sync + npm install (frontend, bruno) + Playwright's Chromium
cp tell-backend/.env.example tell-backend/.env       # then edit: database, LLM, Google sign-in
cd tell-frontend && sudo env "PATH=$PATH" npx playwright install-deps chromium   # once: system libraries Chromium needs (Ubuntu/WSL)
```

## Every day

| I want to… | Command | Alias / raw command |
|---|---|---|
| Start the whole app | **In VS Code: <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd>** (2 terminals side by side) | `make dev` (both in the current terminal, <kbd>Ctrl</kbd>+<kbd>C</kbd> stops both) |
| Start the backend only | `make back` | `cd tell-backend && uv run tell-backend` → http://localhost:8000/docs |
| Start the frontend only | `make front` | `cd tell-frontend && npm run dev` → http://localhost:5173 |
| See all commands | `make help` | |

<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> runs the **TELL: start** task from [`.vscode/tasks.json`](.vscode/tasks.json):
a *TELL: backend* and a *TELL: frontend* terminal, split side by side in VS Code's panel. To start or restart just
one: **Terminal → Run Task…** → *TELL: backend* / *TELL: frontend*. Stop: the 🗑 icon on the terminal, or
**Terminal → Terminate Task…**.

The `tell` shell alias (in `~/.bashrc` between `# >>> tell >>>` and `# <<< tell <<<`) opens the project in VS Code
when typed outside it, and reminds you of <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> when typed in VS Code's
terminal: a shell command can't start VS Code tasks itself.

## Database (Neon Postgres + Alembic)

The backend reads `TELL_DATABASE_URL` from `tell-backend/.env`: currently your **Neon** project
(`empty-pine-25783381`, Frankfurt). Comment that line and uncomment the SQLite one to work offline.

| I want to… | Command |
|---|---|
| Apply migrations | `make db-upgrade` (also done automatically each time the backend starts) |
| Create a migration after editing `models/` | `make db-revision m="add word.example"` → **read the file** → `make db-upgrade` |
| Undo the last migration | `make db-downgrade` |
| Where is the DB at? / list migrations | `make db-current` / `make db-history` |
| Open a SQL shell on Neon | `neon connection-string --project-id empty-pine-25783381 --psql` (needs `psql`) |
| Browse tables in a UI | Neon console → project → **Tables** / **SQL Editor** |
| A throwaway copy of the DB to try a migration | `neon branches create --name try-x --project-id empty-pine-25783381` (see backend README) |

Full workflow and gotchas: [tell-backend/README.md → Database](tell-backend/README.md#database).

## Quality checks

| Check | All | Backend (`tell-backend/`) | Frontend (`tell-frontend/`) |
|---|---|---|---|
| Auto-format / auto-fix | `make format` | `uv run ruff format src tests && uv run ruff check --fix src tests` | `npm run lint:fix` |
| Lint | `make lint` | `uv run ruff check src tests` | `npm run lint` (oxlint) |
| Types | `make typecheck` | `uv run mypy` | `npm run typecheck` (tsc) |
| Unit tests | `make test` | `uv run pytest` | `npm test` (Vitest) |
| API tests (Bruno) | `make api-test` | `cd bruno && npm test` | |
| Browser tests (Playwright) | `make e2e` | | `npm run e2e` |
| **Everything, before a commit** | **`make check`** | | |
| Live AI checks (real model) | `make test-ai` (`PROVIDER=claude`…) | `TELL_LIVE_PROVIDER=vllm uv run pytest tests_live` | |

None of the test commands touch your Neon database or your running dev servers: pytest uses a temp SQLite,
Bruno and Playwright each start their own backend (temp SQLite, fake LLM) on their own port.

**Two kinds of AI tests.** `make check` uses a *fake* model with canned answers: it proves the plumbing, never how a
real model behaves. So:

- `make test-ai` sends ~35 real requests (≈1 min) to the model you choose and checks the answers the way a learner
  would notice them. It checks the right base form, article and meaning; that the buddy answers instead of echoing
  you and corrects obvious mistakes; that a correct sentence isn't "corrected"; that Write says what your sentence
  means; and that the translator and exercises answer in the right languages. Each failure names the bad behaviour.
  Run it after changing a prompt, a validator or the model. A model is never 100 % consistent: a rare one-off failure
  is noise, the same failure every time is a bug.
- What those runs found and the app can catch without AI is fixed by rules, and tested in `make check`
  ([`tests/test_ai_guards.py`](tell-backend/tests/test_ai_guards.py)): starter words answered from the checked list
  (forms included: ging → gehen), noun genders from suffixes, impossible participles dropped, verb tables rebuilt from
  their principal parts (checked against all 420 starter verbs), "haben" with a "sein" verb, the practised word
  missing from a sentence, examples cleaned of quotes and translations, no prompt asking JSON mode for a bare list.

What Qwen3-4B (vLLM) still gets wrong in `make test-ai`, beyond what rules can safely catch: it sometimes calls an
unfinished sentence correct, accepts "ich habe … nach Berlin gefahren" (fahren can take haben, so no rule can
decide), and misses some case mistakes in Talk ("ein Hund" → einen). A bigger model (Claude, GPT) fixes those.

## Configuration at a glance (`tell-backend/.env`)

| Variable | What |
|---|---|
| `TELL_DATABASE_URL` | Neon: `postgresql+psycopg://…?sslmode=require` (direct, not pooled) · local: `sqlite:///./tell.db` |
| `TELL_LLM_MODE` | Default AI: `fake` (canned answers), `claude`, `openai`, `ollama` or `vllm` |
| `TELL_ANTHROPIC_API_KEY`, `TELL_OPENAI_API_KEY` | Turn on Claude / OpenAI in Settings |
| `TELL_LLM_URL`, `TELL_LLM_MODEL`, `TELL_LLM_API_KEY` | Your Ollama server on Google Cloud |
| `TELL_VLLM_URL`, `TELL_VLLM_MODEL` | vLLM on your own GPU (default `http://localhost:8001/v1`, the model it serves) |
| `TELL_GOOGLE_CLIENT_ID`, `TELL_SESSION_SECRET`, `TELL_ALLOWED_EMAILS` | Google sign-in (empty client ID = no accounts, single local user) |
| `TELL_ADMIN_EMAILS` | Accounts that are always admins: the admin page (users per day, who uses the app, feedback) |

Full list: [`tell-backend/.env.example`](tell-backend/.env.example). Never commit `.env` (it's git-ignored).

## Choosing the AI

Open **Settings** (the gear or your avatar, top right): profile, a few numbers, and which AI answers you:
**Claude**, **OpenAI** (or any compatible API), **Ollama** (your GCP server), **vLLM** (your own GPU) or **Demo**
(canned answers).
"Test" sends a tiny prompt and shows the answer time or the exact error. The choice is saved per user.

A provider can be picked once it is set up in `tell-backend/.env` (then restart the backend):

| Provider | In `.env` |
|---|---|
| Claude | `TELL_ANTHROPIC_API_KEY=…` (from console.anthropic.com; pay-per-use, separate from a claude.ai plan) |
| OpenAI | `TELL_OPENAI_API_KEY=…` (`TELL_OPENAI_URL` for Mistral, Groq, OpenRouter…) |
| Ollama | `TELL_LLM_URL=http://<gcp-host>:11434`, `TELL_LLM_MODEL=…` |
| vLLM | nothing: it expects `http://localhost:8001/v1`, where `make vllm` serves (see below) |

### A local model on your GPU (vLLM)

Free, private and offline, on an NVIDIA GPU (8 GB is enough; on Windows, inside WSL2 with the usual Windows NVIDIA
driver, no CUDA install needed):

```bash
make vllm-install   # once: vLLM in its own virtualenv ~/vllm-env (PyTorch + CUDA, a few GB)
make vllm           # serves Qwen/Qwen3-4B-AWQ on http://localhost:8001/v1 (first run downloads ≈2.7 GB)
```

The install needs no `sudo`. vLLM compiles its kernels at start-up with a C compiler, and WSL has none by default,
so `vllm-install` uses a uv-managed Python (it has the headers) and Zig's compiler (`ziglang` package, installed as
`~/vllm-env/bin/cc`). Start-up takes ~40 s (the kernels are compiled once, then cached); answers come in 1–3 s.

Then pick **vLLM** in Settings and press **Test**. Keep that terminal open while you use the app; Ctrl+C frees the
GPU. The default fits an 8 GB card: Qwen3-4B quantized to 4 bits, 8k tokens of context (≈5.6 GB of GPU memory).
Its "thinking" is turned off (`enable_thinking: false`): that's 10× faster and, on these short tasks, no worse.
Expect correct JSON and decent German, but it's a small model. It misses some mistakes in Talk, its French is
shakier, and it sometimes forgets a noun's article (the backend then takes it from the starter list, compounds
included).
Another model: `make vllm VLLM_MODEL=Qwen/Qwen2.5-7B-Instruct-AWQ` (tighter on 8 GB) or a Gemma (`google/gemma-…`
needs `hf auth login` and accepting its license on Hugging Face first). If it runs out of GPU memory, lower
`VLLM_ARGS`, e.g. `make vllm VLLM_ARGS="--max-model-len 4096 --gpu-memory-utilization 0.8 --enforce-eager"`.

Each user can also paste their **own key** (or Ollama / vLLM address) in Settings: it is stored encrypted in the database
with `TELL_SECRET_KEY` (from `.env`) and only ever shown masked (`sk-ant…a1b2`); their key wins over the server's. Everything goes through `call_llm` in
[`llm/client.py`](tell-backend/src/tell_backend/llm/client.py), the providers are in
[`llm/providers.py`](tell-backend/src/tell_backend/llm/providers.py). How the pipeline works:
[tell-backend/README.md → AI pipeline](tell-backend/README.md#ai-pipeline).

## Google sign-in

Off by default. To turn it on:
1. Google Cloud Console → **APIs & Services → OAuth consent screen** (now called *Google Auth Platform*):
   *External*, app name, your email; under **Audience**, add yourself as a test user.
2. **Credentials → Create credentials → OAuth client ID** → *Web application*; **Authorized JavaScript origins**:
   `http://localhost:5173` and `http://localhost` (+ your domain later). No redirect URI.
3. In `tell-backend/.env`: `TELL_GOOGLE_CLIENT_ID=<client id>` (ends in `.apps.googleusercontent.com`; not secret, no
   client secret needed) and `TELL_ALLOWED_EMAILS=["you@gmail.com"]`. `TELL_SESSION_SECRET` must be set too.
4. Restart the backend, open http://localhost:5173 (not 127.0.0.1: Google only accepts the origins listed).

The frontend shows Google's button; the backend checks the ID token with Google's keys and sets an httpOnly session
cookie (30 days). The **first** Google account to sign in takes over what the `local` user made while sign-in was off
(words, songs, exam scores, AI settings), as long as it has no words of its own yet.

## Deploying (cheapest: Google Cloud Run + Neon, ≈ 0 €/month)

One Docker image ([`Dockerfile`](Dockerfile)) holds everything: the React app is built and served by the backend,
next to the API, at **one address** (no CORS; the session cookie just works). At start it applies the migrations,
then listens on `$PORT`, so it runs on any container host.

**Why Cloud Run:** it scales to zero, so you pay only while someone uses the app, and its monthly free tier
(2 million requests, 180,000 vCPU-seconds) is far beyond one learner's use. It gives HTTPS and a
`https://tell-….run.app` address. The database stays on Neon's free plan. A credit card is needed to open a Google
Cloud billing account, but nothing is charged inside the free tier (a few cents at most for storing the image).
The catch: after ~15 min idle, the first visit takes 2–4 s to wake up.
Alternatives: Render's free plan (sleeps too, ~50 s to wake up); Fly.io or Koyeb (~2–5 €/month, always on).

**Before:** Google sign-in must be on (`TELL_GOOGLE_CLIENT_ID`, see [Google sign-in](#google-sign-in)), or anyone
with the link would use your deck; `make deploy` refuses otherwise. Also `TELL_SESSION_SECRET`, `TELL_SECRET_KEY`
and `TELL_ALLOWED_EMAILS` in `tell-backend/.env`. Your deck made without sign-in moves to your Google account by
itself the first time you sign in.

**Once** (install [gcloud](https://cloud.google.com/sdk/docs/install), then):

```bash
gcloud auth login
gcloud projects create tell-$RANDOM --set-as-default     # or: gcloud config set project YOUR_PROJECT_ID
gcloud billing projects link $(gcloud config get project) --billing-account=$(gcloud billing accounts list --format='value(name)' --limit=1)
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com
```

**Deploy** (also to update: same command; Google builds the image itself, Docker isn't needed on your PC):

```bash
make deploy
```

**Secrets go to a vault: Google Cloud Secret Manager.** [`scripts/deploy.py`](tell-backend/scripts/deploy.py)
reads `tell-backend/.env` and stores each secret (database URL, `TELL_SESSION_SECRET`, `TELL_SECRET_KEY`, API keys) as
a Secret Manager secret (`tell-database-url`, `tell-session-secret`…). It adds a new version only when the value in
`.env` changed, disables the old ones, and lets Cloud Run read them. Cloud Run loads them when it starts
(`--set-secrets`), so they never show in the service's settings. Values are never printed or typed on a command line.
The rest (Google client id, allowed and admin emails, AI defaults) are plain settings. Local-only AI addresses (your
vLLM/Ollama) are left out. Nothing secret is uploaded with the code ([`.gcloudignore`](.gcloudignore)). Cost: free
at this size (6 secret versions and 10,000 reads a month are free; then a few cents).
`.env` stays the one place you edit: change a value there and `make deploy` again. To see or change a secret
in the console: Security → Secret Manager. `TELL_SESSION_SECRET` and `TELL_SECRET_KEY` must stay the same forever (the
app refuses to start without the first; changing the second makes saved API keys unreadable).

**Example sentences are translated into the app's language** under each sentence on the cards. Each one is
translated by the AI the first time someone sees it, and kept in the database for everyone (the starters' sentences
are the same for all), so it is paid for once. `make translate-starters` counts what's left, and
`make translate-starters GO=1 AI=vllm` translates all the starters' sentences ahead with your vLLM (`make vllm`
first; without `AI`, the server's AI) (about 10,000
sentences into 3 or 4 languages: some 950 calls; it can be stopped and run again).

**Old images are deleted.** Each deploy builds a new image of the app in Artifact Registry
(`cloud-run-source-deploy/tell`), and stored images are paid for. After a successful deploy, only the 5 newest are
kept (`KEEP_IMAGES` in the script); a revision whose image is gone can no longer be rolled back to.

**Then**, once: Google Cloud Console → APIs & Services → Credentials → your OAuth client → **Authorized JavaScript
origins** → add the `https://tell-….run.app` address that `make deploy` printed.

**A nicer free address: `https://tell-language-learner.web.app`** (Firebase Hosting). Firebase is Google's
toolbox for app developers, built on Google Cloud (same project, same billing account). TELL uses only one of its
parts, **Hosting**: a fast worldwide server with free HTTPS that gives each site a `NAME.web.app` address. Here it holds
almost nothing (only the icons); [`firebase.json`](firebase.json) sends every other request to the Cloud Run app,
which does all the work. Free plan: 10 GB stored and 360 MB served a day, far more than this app uses.

```bash
make firebase      # once: signs in to Firebase (browser), adds Firebase to the gcloud project, creates the site, publishes
```

Then add `https://tell-language-learner.web.app` to the OAuth client's **Authorized JavaScript origins** (as above).
Nothing to redo after a `make deploy`: Firebase always sends to the latest version of the app. Run `make firebase`
again only if you change `firebase.json`. If the name is taken, pick another in `firebase.json` and the Makefile.
Things to know: Firebase passes on only the cookie named `__session` (that's why TELL's sign-in cookie has that name),
and cuts a request after 60 s (a slow AI answer longer than that fails; Gemini, Claude and OpenAI answer well
within it). Its cache keeps only what the app marks `public` (icons, scripts, the starter list); API answers are
`private`. The `….run.app` address keeps working.

**Your own address** (e.g. `tell-language-learner.com`, ≈ 10 €/year for the domain; the HTTPS certificate is free):
1. Buy the domain at a registrar (Cloudflare Registrar, Porkbun or OVH sell `.com` at about cost price).
2. Prove it's yours to Google, once: `gcloud domains verify tell-language-learner.com` opens Search Console; it gives a
   `TXT` record to add at the registrar (DNS settings), then press Verify. Use the same Google account as gcloud.
3. `make domain` (or `make domain DOMAIN=other.com`) maps the domain and `www.` to the app and prints the DNS records
   to add at the registrar: four `A` and four `AAAA` records for the domain itself, a `CNAME` to
   `ghs.googlehosted.com` for `www`. If the registrar is Cloudflare, set them to "DNS only" (grey cloud), not proxied.
4. Wait: DNS takes minutes to a few hours, then Google issues the certificate (up to ~1 hour more). Check with
   `gcloud beta run domain-mappings describe --domain tell-language-learner.com --region europe-west1`.
5. Add `https://tell-language-learner.com` and `https://www.tell-language-learner.com` to the OAuth client's
   **Authorized JavaScript origins** (as above), or Google sign-in fails on the new address.

Cloud Run's domain mapping is free but in "preview" and only in some regions (europe-west1, the default here, is one).
The `….run.app` address keeps working too.

**The AI online.** The deployed app can't reach the vLLM or Ollama on your PC: online, an address at `localhost`
shows "Not set up", and if you chose it while working locally (the choice is saved in your account, shared by both)
the server's default answers instead until you pick another one. Cheapest options:
- each user pastes their own key in Settings: e.g. **OpenAI** (it takes any OpenAI-compatible API) with Google
  Gemini (URL `https://generativelanguage.googleapis.com/v1beta/openai/`, key from aistudio.google.com), or Groq /
  OpenRouter free models, or Claude/OpenAI (paid per use). Once the key is saved, the Model field lists the models
  that API offers today (Google retires old ones, e.g. `gemini-2.5-flash` for new users: take a current
  `…-flash` or `…-flash-lite`);
- keep your GPU: expose vLLM with a free Cloudflare Tunnel (`cloudflared tunnel --url http://localhost:8001`), start
  vLLM with `--api-key` and put that address + key under vLLM in Settings. It works only while your PC is on.

Keep `TELL_ALLOWED_EMAILS` set: only those Google accounts can sign in, so nobody else uses the server (or your
keys).

## Claude Code + Neon

The Neon plugin is installed for Claude Code (user level): skills `neon`, `neon-postgres`, … and the Neon MCP
server. In a new session run `/mcp` → **neon** → sign in once, so Claude can inspect the database directly.
The `neon` CLI is installed globally (`npm i -g neon`) and signed in (`neon me`).

## Not done yet

- Listening exams use the browser's speech synthesis (as in the prototype).
