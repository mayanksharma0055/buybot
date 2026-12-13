import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";
var srcDir = fileURLToPath(new URL("./src", import.meta.url));
export default defineConfig({
    plugins: [react()],
    resolve: {
        alias: {
            "@": srcDir,
        },
    },
    server: {
        host: true,
        port: 5173,
    },
});
