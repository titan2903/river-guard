import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// base relatif: build bisa disajikan backend di /scene/ maupun dari folder lain
export default defineConfig({
  plugins: [react()], base: './',
  build: { rollupOptions: { input: { main: 'index.html', template: 'template.html' } } },   // template.html = scene dasar
})
