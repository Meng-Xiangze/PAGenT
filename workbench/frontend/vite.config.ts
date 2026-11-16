import { defineConfig } from 'vite';
export default defineConfig({build:{outDir:'../polymer_pathway_ui/static',emptyOutDir:false},server:{proxy:{'/api':'http://127.0.0.1:8765'}}});
