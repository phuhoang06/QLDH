import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

// VITE_BASE là đường dẫn con khi đưa lên GitHub Pages (ví dụ /QLDH/).
export default defineConfig({
  base: process.env.VITE_BASE ?? '/',
  plugins: [react()],
  test: {
    environment: 'jsdom',
    setupFiles: ['./src/test-setup.ts'],
    globals: true,
  },
})
