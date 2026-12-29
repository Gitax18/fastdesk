import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  envDir: "..", // share the env file in the repo root; only VITE_ values reach the browser
  server: { port: 5173, strictPort: true }, // must match CORS_ORIGINS
});
