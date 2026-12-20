import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // Read .env from the repository root, the same file docker compose uses.
  envDir: '..',
})
