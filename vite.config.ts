import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  base: '/mutets-project/',
  plugins: [react()],
  server: { host: '0.0.0.0', port: 5173, allowedHosts: ['5173-ipmproqyoff9fhv74mhhi-a54ebf39.us5.manus.computer'] },
})
