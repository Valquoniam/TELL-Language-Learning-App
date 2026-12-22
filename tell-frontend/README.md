# tell-frontend

React 19 + TypeScript app for TELL, built with Vite. Managed with **npm** (Node 22: `nvm use 22`); run every command
from this folder. The backend must be running for `npm run dev` (see [`../tell-backend`](../tell-backend/README.md)).

```bash
npm install
npm run dev          # http://localhost:5173 — /api is proxied to http://localhost:8000
```

## Commands

| Task                       | Command                                                                                   |
| -------------------------- | ----------------------------------------------------------------------------------------- |
| Dev server (hot reload)    | `npm run dev`                                                                             |
| Production build → `dist/` | `npm run build` (type-checks first)                                                       |
| Serve the build locally    | `npm run preview`                                                                         |
| Lint (oxlint)              | `npm run lint` · auto-fix: `npm run lint:fix`                                             |
| Format (Prettier)          | `npm run format` · check only: `npm run format:check` (config: `.prettierrc.json`)        |
| Type check (tsc)           | `npm run typecheck`                                                                       |
| Unit tests (Vitest, jsdom) | `npm test` · watch mode: `npm run test:watch` · one test: `npx vitest run -t "flashcard"` |
| Browser tests (Playwright) | `npm run e2e` · interactive UI: `npm run e2e:ui` · last report: `npm run e2e:report`      |
| Add a dependency           | `npm i <pkg>` · dev only: `npm i -D <pkg>`                                                |

## Configuration

`.env` / `.env.local` in this folder (template: [`.env.example`](.env.example)):

| Variable           | Default                 | What                                                                       |
| ------------------ | ----------------------- | -------------------------------------------------------------------------- |
| `VITE_BACKEND_URL` | `http://localhost:8000` | Where the dev server forwards `/api` ([`vite.config.ts`](vite.config.ts))  |
| `VITE_API_URL`     | same origin             | API base URL for production builds, if the backend lives on another domain |

The Google client ID is **not** configured here: the app fetches it from `GET /api/auth/config`.

## Code layout

```
src/
  main.tsx          entry: <AppProvider><App/></AppProvider>
  App.tsx           gating (loading / server down / sign-in / app), header, bottom nav with 8 tabs
  lib/api.ts        every backend call, typed (fetch with cookies; 401 → back to sign-in)
  lib/types.ts      shared types (Word, Song, ExamSpec…), mirror of the backend's …Read schemas
  lib/context.tsx   global state: auth, language, word deck (synced incrementally), toasts
  lib/deckCache.ts  the deck kept in IndexedDB between visits, merged with /words/changes
  lib/lang.ts       languages, levels, labels (mirror of the backend's data/languages.py)
  lib/words.ts      same-word check (mirror of the backend's 409 rule), word families from the "why" breakdowns,
                    what a flashcard asks for (only what its back shows)
  lib/talk.ts       talking buddy: words of a message, which deck card a form belongs to (ging → gehen,
                    stehe … auf → aufstehen), speech in and out
  components/       common.tsx (Headword, Why, EntryCard, Modal, DeleteButton…) · SignIn.tsx (Google button)
  tabs/             WordsTab · DeckTab · CardsTab · WriteTab · PracticeTab · TalkTab · TranslatorTab · LevelsTab · SongsTab · TestsTab · SettingsTab (opened from the header button)
  styles.css        all styles (mobile-first)
  App.test.tsx      Vitest tests with an in-memory fake backend
e2e/app.e2e.ts      Playwright: main user flows
e2e/layout.e2e.ts   Playwright: desktop vs mobile layout, keyboard shortcuts
```

Every tab but Words is its own chunk (`lazy()`), loaded the first time it is opened; after that it stays mounted
(so a running exam survives switching tabs) and only the active `<section>` has class `on`. First load: 82 KB
of gzipped JS instead of 97 KB.

**Low network use:** the deck is shown from the browser's copy at once, then only changes are fetched; adding
from Levels updates the list locally instead of reloading the deck; the starter lists and word look-ups (Talk) are
fetched once per session.

### Look & theme

"Parchment & forest": warm parchment background with an elvish filigree (curling vines, spirals, leaves),
forest green actions, gold accents; dark mode is a forest at night. Everything is in `src/styles.css`:

- **Colours** are CSS variables at the top: `:root` (light) and `:root[data-theme='dark']`. Change a colour there
  and the whole app follows (`--ac` = green actions, `--gold`, `--bg`, `--card`, `--der/--die/--das` = gender colours).
- **Filigree**: `body::before`, an inline SVG tile used as a _mask_, so its colour is just `--filigree`.
  The gold corner flourishes on flashcards work the same way (`.fc::before/::after`).
- **Fonts** (bundled with npm, no Google request): _Cormorant Garamond_ for titles, headwords, lyrics and scores;
  _Nunito Sans_ for everything else.
- **Dark mode**: the moon/sun button in the header (`lib/theme.ts`) saves the choice in `localStorage`; the default
  follows the system. A tiny script in `index.html` applies it before the first paint, so there's no white flash.
- **Logo**: `components/Logo.tsx` (also `public/favicon.svg`).
- **No emojis**: icons come from [lucide-react](https://lucide.dev/icons), the same set as the tab bar. Inside text,
  give them `className="i"` (`<RotateCw className="i" /> Regenerate`); `ok-ic`/`bad-ic` colour a right/wrong mark.
- **App icon**: `public/icon.svg` (rounded, with the gold filet) and `public/icon-maskable.svg` (full bleed, for
  Android). After editing either, run `npm run icons` to re-render `icon-192/512.png`, `icon-maskable-512.png` and
  `apple-touch-icon.png`. `public/manifest.webmanifest` makes TELL installable: Chrome/Edge show an install button in
  the address bar, on a phone use "Add to Home screen". Phones only offer it over HTTPS, so once it's deployed.

### Phone and desktop layouts

Mobile-first: the base styles in `styles.css` are the phone layout (bottom tab bar, one column). From **1024 px**
wide (`@media (min-width: 1024px)` at the end of `styles.css`, and `useIsDesktop()` in `lib/media.ts` for the rare
case where the markup differs):

|                  | Phone / tablet | Desktop                                                                                                                                                            |
| ---------------- | -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Navigation       | bottom tab bar | left sidebar with the TELL logo                                                                                                                                    |
| Two-sided tabs   | stacked        | `.split` grid: Words (form · list), Write, Practice, Trad (input · result), Tests (text · questions), Songs (lyrics · word panel), Talk (conversation · word card) |
| Song word lookup | modal          | side panel next to the lyrics                                                                                                                                      |
| Cards            | full width     | centred (`.narrow`), keyboard: <kbd>Space</kbd> flip, <kbd>←</kbd> again, <kbd>→</kbd> knew it                                                                     |
| Deck             | stacked        | `.split.deck`: filters stay on the left (320px), entries on the right, conjugations 3 tenses a row                                                                 |
| Levels           | one column     | 2-column grid                                                                                                                                                      |

Helpers: `.split` > `.split-a` / `.split-b` (add `.sticky` to keep a side in view while the other scrolls,
`.wide-b` for a wider right side), `.narrow`, `.desk` / `.mob` (show only on desktop / phone), `.placeholder`.

**Adding a backend call:** add the type to `lib/types.ts`, the function to `lib/api.ts`, then use it in a tab.

## Tests

**Vitest** ([`src/App.test.tsx`](src/App.test.tsx)): fast, no server. `fetch` is replaced by a small fake
backend in the test file, so add a route there when a tab calls a new endpoint.

**Playwright** ([`e2e/`](e2e/), config [`playwright.config.ts`](playwright.config.ts)): real Chromium, real app,
real backend. `npm run e2e` starts its own servers and stops them afterwards:

- backend on **:8777** with a fresh SQLite DB (`node_modules/.tmp/e2e.db`), `TELL_LLM_MODE=fake`, no Google sign-in;
- Vite on **:5174** proxying to it.

So it never touches your dev servers (8000/5173) or Neon. Each test runs twice: **desktop** and **mobile** (Pixel 7).
On failure you get a screenshot and a trace in `test-results/`; open the trace with
`npx playwright show-trace test-results/<test>/trace.zip`, or the whole report with `npm run e2e:report`.

| Task                          | Command                                                                                                              |
| ----------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Only desktop                  | `npx playwright test --project=desktop`                                                                              |
| One test                      | `npx playwright test -g "translator"`                                                                                |
| Watch the browser             | `npx playwright test --headed`                                                                                       |
| Step through                  | `npx playwright test --debug`                                                                                        |
| Record a new test by clicking | `npx playwright codegen http://localhost:5173` (with the app running: <kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd>) |

One-time setup: `npx playwright install chromium` (browser) and, on Ubuntu/WSL,
`sudo env "PATH=$PATH" npx playwright install-deps chromium` (system libraries; without them Chromium fails to start with
`error while loading shared libraries`).

Tips for writing tests: select by role/placeholder/text (`getByRole('button', { name: 'Save' })`), scope to the
visible tab with `page.locator('section.on')`, and give created data a unique name per project
(`info.project.name`) since both projects share the backend.
