import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { TanStackRouterVite } from '@tanstack/router-plugin/vite';
import tailwindcss from '@tailwindcss/vite';

export default defineConfig({
  plugins: [
    TanStackRouterVite({ routesDirectory: './src/app/routes', generatedRouteTree: './src/app/routes/route-tree.gen.ts' }),
    react(),
    tailwindcss(),
  ],
  resolve: {
    alias: {
      '@': resolve(__dirname, './src'),
      '@app': resolve(__dirname, './src/app'),
      '@ui': resolve(__dirname, './src/ui'),
      '@hooks': resolve(__dirname, './src/app/hooks'),
      '@services': resolve(__dirname, './src/app/services'),
      '@entities': resolve(__dirname, './src/app/entities'),
      '@routes': resolve(__dirname, './src/app/routes'),
      '@lib': resolve(__dirname, './src/app/lib'),
      '@components': resolve(__dirname, './src/ui/components'),
      '@pages': resolve(__dirname, './src/ui/pages'),
      '@styles': resolve(__dirname, './src/ui/styles'),
    },
  },
});
