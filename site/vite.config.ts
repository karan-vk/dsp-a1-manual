import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// BASE lets the site be deployed under a sub-path: BASE=/dsp-a1/ bun run build
export default defineConfig({
  base: process.env.BASE ?? '/',
  plugins: [react()],
  build: {
    target: 'es2022',
    sourcemap: false,
    chunkSizeWarningLimit: 700,
  },
  server: { port: 5173 },
});
