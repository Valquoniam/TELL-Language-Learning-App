# bruno — TELL API collection

Every endpoint of the TELL API as a [Bruno](https://www.usebruno.com) request (`.bru` files, plain text, versioned
with the code), plus a runner that checks them all automatically.

```bash
npm install          # once: installs the Bruno CLI (@usebruno/cli)
npm test             # throwaway backend + every request + checks
```

## Commands

| Task | Command |
|---|---|
| Run everything against a **throwaway backend** | `npm test` (= `./run-api-tests.sh`) |
| Run against **your running backend** (<kbd>Ctrl</kbd>+<kbd>Shift</kbd>+<kbd>B</kbd> / `make dev`) | `npm run test:live` (= `./run-api-tests.sh --live`) |
| Against another URL | `BASE_URL=http://127.0.0.1:8001 ./run-api-tests.sh --live` |
| Other port for the throwaway backend | `PORT=8799 npm test` |
| One folder only | `./run-api-tests.sh "02 Words"` |
| JSON / HTML / JUnit report | `./run-api-tests.sh --reporter-html report.html` (also `--reporter-json`, `--reporter-junit`) |
| Click through requests by hand | Bruno desktop app → **Open Collection** → this folder → environment **local** |

`npm test`:
1. creates a temp SQLite DB and runs `alembic upgrade head` on it;
2. starts the backend on **:8765** with `TELL_LLM_MODE=fake` and no Google sign-in;
3. runs `bru run -r --env local --env-var baseUrl=http://127.0.0.1:8765`;
4. stops the backend, deletes the DB, and exits non-zero if any check failed (backend log printed on failure).

It never touches Neon or your dev server. `--live` uses whatever DB your running backend uses (e.g. Neon), and
leaves it as it found it (see below). It only works with Google sign-in off, since requests carry no session cookie.

## Layout

Folders run in order; files inside a folder run by their number.

| Folder | Requests |
|---|---|
| `01 Before` | health, meta, auth config, me, then **snapshot** of word/song/score counts |
| `02 Words` | create → get → list → update (PATCH) → review ×2 → create verb → enrich (8 tenses) → edit Partizip II → explain → duplicate = 409 → delete ×2 → get = 404 → invalid = 422 → changes since (deck sync) |
| `03 Levels` | list starters, add starters, generate words, generate idioms — each **deletes the words it added** |
| `04 AI` | autofill, suggest word / sentence, check sentence, exercise + check, translate, lookup, talking-buddy chat (nothing saved) |
| `05 Songs` | create → get → list → update → key vocabulary → delete → get = 404 |
| `06 Exams` | spec, reading / listening / writing parts, mark, record score → lower score (best kept) → list → delete |
| `07 Settings` | read settings (remembers your AI choice) → choose demo → unknown provider 422 → test connection (demo only, free) → restore your choice → key for demo 422 (real keys are only tested in pytest, so a --live run never touches yours) |
| `99 After` | counts **equal the snapshot** from `01 Before` |
| `environments/local.bru` | `baseUrl` (default `http://localhost:8000`; the runner overrides it) |

### The "leave no trace" rule

Every request that creates something is followed, in the same folder, by the requests that update and **delete**
it, and a GET that expects 404. Endpoints that create several rows at once (levels) delete them in their
post-response script. `99 After` fails if anything was left behind.

Known exception: `06 Exams/09 Delete score` removes the **C1 Lesen** score; with `--live`, a real C1 Lesen best score
of yours would be deleted too.

## Writing a request

A `.bru` file:

```
meta {
  name: Update word
  type: http
  seq: 4                       # order inside the folder
}

patch {
  url: {{baseUrl}}/api/words/{{wordId}}
  body: json
  auth: none
}

body:json {
  { "en": "updated test word" }
}

script:post-response {
  bru.setVar("wordId", res.body.id);          // pass values to later requests as {{wordId}}
  // extra calls: await bru.sendRequest({ method: "DELETE", url: bru.getEnvVar("baseUrl") + "/api/words/" + id })
}

tests {
  test("status 200", () => expect(res.status).to.equal(200));
  test("updated", () => expect(res.body.en).to.equal("updated test word"));
}

docs {
  Free text shown in the Bruno app.
}
```

- `res.status`, `res.body` = the response; `expect` is [Chai](https://www.chaijs.com/api/bdd/).
- `bru.setVar` / `bru.getVar` / `{{var}}` carry values between requests in one run.
- Name files `NN Name.bru`, keep `seq` equal to `NN`.
- For a new resource: new numbered folder (before `99 After`), create → get → update → delete → 404, and add its
  count to `01 Before` / `99 After` if it's stored.
