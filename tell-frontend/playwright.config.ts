import { defineConfig, devices } from '@playwright/test'
import { homedir } from 'node:os'

// End-to-end tests: a real backend (fresh SQLite DB, fake LLM, no Google sign-in) and the real Vite app,
// on their own ports so they never touch your dev servers or your Neon database.
const API_PORT = 8777
const APP_PORT = 5174
const DB = 'node_modules/.tmp/e2e.db'
const PATH = `${homedir()}/.local/bin:${process.env.PATH}` // where uv lives

export default defineConfig({
  testDir: 'e2e',
  testMatch: '**/*.e2e.ts', // not *.test.ts: those are Vitest's
  fullyParallel: false, // one shared backend
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: [['list'], ['html', { open: 'never' }]],
  use: {
    baseURL: `http://127.0.0.1:${APP_PORT}`,
    // The first-visit walkthrough and tutorial are marked as seen, so it doesn't cover what the tests click (tour.e2e.ts tests it).
    storageState: {
      cookies: [],
      origins: [
        {
          origin: `http://127.0.0.1:${APP_PORT}`,
          localStorage: [
            { name: 'tell-tour', value: 'done' },
            { name: 'tell-walk', value: 'done' }, // the walkthrough too (walkthrough.e2e.ts replays it)
          ],
        },
      ],
    },
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: [
    { name: 'desktop', use: { ...devices['Desktop Chrome'] } },
    { name: 'mobile', use: { ...devices['Pixel 7'] } },
  ],
  webServer: [
    {
      command: `rm -f ../tell-frontend/${DB} && uv run alembic upgrade head && uv run uvicorn tell_backend.main:app --host 127.0.0.1 --port ${API_PORT}`,
      cwd: '../tell-backend',
      url: `http://127.0.0.1:${API_PORT}/api/health`,
      env: {
        PATH,
        TELL_DATABASE_URL: `sqlite:///../tell-frontend/${DB}`,
        TELL_LLM_MODE: 'fake',
        TELL_GOOGLE_CLIENT_ID: '',
      },
      reuseExistingServer: false,
      timeout: 60_000,
    },
    {
      // --bypass-lock: run alongside your own `npm run dev` (Vite allows one dev server per project by default)
      command: `npx vite --host 127.0.0.1 --port ${APP_PORT} --strictPort --bypass-lock`,
      url: `http://127.0.0.1:${APP_PORT}`,
      env: { VITE_BACKEND_URL: `http://127.0.0.1:${API_PORT}` },
      reuseExistingServer: false,
      timeout: 60_000,
    },
  ],
})
