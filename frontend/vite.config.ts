import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],

  // Configuration du serveur de développement
  server: {
    host: true,
    port: 5173,

    proxy: {
      "/api": {
        target: "http://localhost:5000",
        changeOrigin: true,
        secure: false,
      },
    },
  },

  // Configuration du build de production
  build: {
    target: "es2020",
    sourcemap: false,

    rollupOptions: {
      output: {
        manualChunks(id: string) {
          if (!id.includes("node_modules")) {
            return undefined;
          }

          // React
          if (
            id.includes("/react/") ||
            id.includes("/react-dom/") ||
            id.includes("/react-router-dom/")
          ) {
            return "vendor-react";
          }

          // React Query + Axios
          if (
            id.includes("/@tanstack/") ||
            id.includes("/axios/")
          ) {
            return "vendor-query";
          }

          // Recharts
          if (id.includes("/recharts/")) {
            return "vendor-charts";
          }

          // React Hook Form
          if (
            id.includes("/react-hook-form/") ||
            id.includes("/@hookform/") ||
            id.includes("/zod/")
          ) {
            return "vendor-forms";
          }

          // Autres dépendances
          return "vendor";
        },
      },
    },
  },

  // Optimisation des dépendances
  optimizeDeps: {
    include: [
      "react",
      "react-dom",
      "react-router-dom",
      "@tanstack/react-query",
      "axios",
      "recharts",
      "react-hook-form",
      "@hookform/resolvers",
      "zod",
    ],
  },
});
