import path from 'path';
import { defineConfig } from 'vitest/config';
import react from '@vitejs/plugin-react';

export default defineConfig({
  plugins: [react()],
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./tests/setup-test.ts'],
    include: ['tests/**/*.spec.{ts,tsx}'],
    coverage: {
      provider: 'v8',
      reporter: ['text', 'json', 'html'],
      include: ['src/**'],
      exclude: ['node_modules/', 'tests/', '**/*.d.ts', 'src/app/routes/route-tree.gen.ts'],
    },
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
      '@app': path.resolve(__dirname, './src/app'),
      '@ui': path.resolve(__dirname, './src/ui'),
      '@hooks': path.resolve(__dirname, './src/app/hooks'),
      '@services': path.resolve(__dirname, './src/app/services'),
      '@entities': path.resolve(__dirname, './src/app/entities'),
      '@routes': path.resolve(__dirname, './src/app/routes'),
      '@lib': path.resolve(__dirname, './src/app/lib'),
      '@components': path.resolve(__dirname, './src/ui/components'),
      '@pages': path.resolve(__dirname, './src/ui/pages'),
      '@styles': path.resolve(__dirname, './src/ui/styles'),
    },
  },
});
