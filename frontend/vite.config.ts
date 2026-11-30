import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The backend base URL is configurable via VITE_API_BASE_URL so the same build
// works against a local backend or the Dockerized one. The /api proxy keeps
// browser requests same-origin during development (no CORS surprises); the
// fetch below uses the explicit base URL to make the wiring visible.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: process.env.VITE_API_BASE_URL ?? "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
