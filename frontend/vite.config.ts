import tailwindcss from '@tailwindcss/vite'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'

// O build vai para dentro do pacote Python (aberto por file:// pelo pywebview),
// por isso base './' e saída em backend/gf_suite/web_dist.
export default defineConfig({
  base: './',
  plugins: [react(), tailwindcss()],
  resolve: { alias: { '@': fileURLToPath(new URL('./src', import.meta.url)) } },
  build: {
    outDir: '../backend/gf_suite/web_dist',
    emptyOutDir: true,
    chunkSizeWarningLimit: 600,
    // Bibliotecas em pedaços próprios: abrem em paralelo e ficam em cache entre versões.
    rolldownOptions: {
      output: {
        advancedChunks: {
          groups: [
            { name: 'react', test: /node_modules[\/](react|react-dom|scheduler|react-router)[\/]/ },
            { name: 'radix', test: /node_modules[\/](radix-ui|@radix-ui)[\/]/ },
            { name: 'motion', test: /node_modules[\/](motion|framer-motion|motion-dom|motion-utils|@number-flow|number-flow)[\/]/ },
            { name: 'data', test: /node_modules[\/](zod|@tanstack|zustand|i18next|react-i18next)[\/]/ },
          ],
        },
      },
    },
  },
  server: { port: 5173, strictPort: true },
})
