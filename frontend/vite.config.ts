import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The /api proxy keeps browser requests same-origin during development (no
// CORS surprises). The target is server-side config: it must NOT use the
// VITE_ prefix, or Vite would inline it into the browser bundle where
// "backend" (the Compose service name) does not resolve.
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": {
        target: process.env.BACKEND_PROXY_TARGET ?? "http://localhost:8000",
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
