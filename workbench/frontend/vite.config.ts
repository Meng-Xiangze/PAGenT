import { defineConfig, type Plugin } from 'vite';

const PART_BYTES = 2_000_000;

/** Keep committed frontend files small enough for a deploy that fetches GitHub blobs.
 *  Split after Vite writes the chunks so import-preload markers are already replaced. */
function splitLargeAssets(): Plugin {
  const written = new Set<string>();
  let output: string;
  return {
    name: 'split-large-assets',
    apply: 'build',
    configResolved(config) { output = config.build.outDir; },
    generateBundle(_, bundle) {
      written.clear();
      for (const file of Object.keys(bundle)) written.add(file);
    },
    async closeBundle() {
      // The frontend tsconfig has no Node types; this plugin runs only in Vite.
      // @ts-ignore
      const fs = await import('node:fs');
      // @ts-ignore
      const path = await import('node:path');
      // @ts-ignore
      const { fileURLToPath } = await import('node:url');
      const root = path.dirname(fileURLToPath(import.meta.url));
      const staticDir = path.resolve(root, output);
      const assets = path.join(staticDir, 'assets');
      const html = fs.readFileSync(path.join(staticDir, 'index.html'), 'utf8');
      const keep = new Set([...html.matchAll(/(?:src|href)="\/assets\/([^"]+)"/g)].map((match) => match[1]));
      for (const name of fs.readdirSync(assets)) {
        if (!written.has('assets/' + name) || /\.part\d+$/.test(name) || keep.has(name)) continue;
        const file = path.join(assets, name);
        const stat = fs.statSync(file);
        if (!stat.isFile() || stat.size <= PART_BYTES) continue;
        const data = fs.readFileSync(file);
        for (const stale of fs.readdirSync(assets)) {
          if (stale.startsWith(`${name}.part`)) fs.unlinkSync(path.join(assets, stale));
        }
        for (let offset = 0, index = 0; offset < data.length; offset += PART_BYTES, index += 1) {
          const end = Math.min(offset + PART_BYTES, data.length);
          fs.writeFileSync(path.join(assets, `${name}.part${String(index).padStart(2, '0')}`), data.subarray(offset, end));
        }
        fs.unlinkSync(file);
      }
    },
  };
}

export default defineConfig({
  define: { global: 'globalThis' },
  resolve: { alias: { events: 'events/' } },
  plugins: [splitLargeAssets()],
  build: {
    commonjsOptions: { transformMixedEsModules: true },
    outDir: '../polymer_pathway_ui/static',
    emptyOutDir: true,
    assetsInlineLimit: 0,
    chunkSizeWarningLimit: 2500,
  },
  server: { proxy: { '/api': 'http://127.0.0.1:8765' } },
});
