import { defineConfig } from 'vite';

export default defineConfig({
  define: { global: 'globalThis' },
  resolve: { alias: { events: 'events/' } },
  build: {
    commonjsOptions: { transformMixedEsModules: true },
    outDir: '../polymer_pathway_ui/static',
    emptyOutDir: true,
    assetsInlineLimit: 0,
    chunkSizeWarningLimit: 2500,
  },
  server: { proxy: { '/api': 'http://127.0.0.1:8765' } },
});
