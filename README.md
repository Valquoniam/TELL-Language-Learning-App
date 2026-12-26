# TELL

The Educative Language Learner: flashcards, lessons, writing practice and an AI tutor that corrects you, all in one
app.

TELL teaches nine languages: German, Spanish, Italian, Portuguese, Swedish, Dutch, French, Russian and Swahili. The
interface is available in English, French, German and Italian.

## Features

- **Your own deck**: add a word and the AI fills in its article, plural, forms, meaning and example sentences. Each
  language comes with 1000+ starter words from A1 to C1.
- **Flashcards** with spaced repetition, and a sentence to write with each card, checked by the AI.
- **Lessons** for every level, with exercises, a final test graded out of 20, and grammar tables.
- **Writing, translation and practice** exercises with corrections and the meaning of what you wrote.
- **Talk**: chat with a native speaker who adapts to your level and gently corrects your mistakes.
- **Songs**: paste lyrics and get them translated line by line.
- **Mock exams** for each level.
- Tap any word in an example, a chat or a song to see its card, or add it to your deck.
- Every word and sentence can be read aloud.
- A daily streak and a progress page.

## Tech stack

- `tell-backend/`: Python, FastAPI, SQLModel + Alembic, LangChain/LangGraph ([README](tell-backend/README.md))
- `tell-frontend/`: React, Vite, TypeScript ([README](tell-frontend/README.md))
- Postgres (or SQLite for local use)
- Works with Claude, OpenAI or any OpenAI-compatible API (Gemini, Groq, OpenRouter...), Ollama, or a local model
  served by vLLM

## Getting started

Requirements: [uv](https://docs.astral.sh/uv/), Node.js 22 and make.

```bash
make install
cp tell-backend/.env.example tell-backend/.env
```

Edit `tell-backend/.env`: the database URL (SQLite works out of the box), and a key for the AI you want to use.
Without a key, the app runs with canned demo answers.

Then start it:

```bash
make dev
```

The app is at <http://localhost:5173> and the API docs at <http://localhost:8000/docs>. The AI can be changed at any time
in Settings, where each user can also add their own key.

To run a model locally on an NVIDIA GPU (8 GB is enough):

```bash
make vllm-install   # once
make vllm
```

Then pick vLLM in Settings.

## Tests

```bash
make check
```

Runs linting, type checks, and the backend, frontend, API and browser tests. `make help` lists every other command.

## License

MIT, see [LICENSE](LICENSE).
