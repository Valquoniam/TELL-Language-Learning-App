import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// In development, /api calls are forwarded to the FastAPI backend.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': { target: process.env.VITE_BACKEND_URL ?? 'http://localhost:8000', changeOrigin: true },
    },
  },
})
