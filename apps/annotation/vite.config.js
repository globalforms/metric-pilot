import { existsSync } from 'node:fs';
import { resolve } from 'node:path';
import { defineConfig } from 'vite';

const checkout = process.env.FORM2AGENT_CHECKOUT;
const editor = checkout && resolve(checkout, 'web/src/research/ResearchBox.tsx');
if (!editor || !existsSync(editor)) {
  throw new Error('Set FORM2AGENT_CHECKOUT to a checkout containing web/src/research/ResearchBox.tsx.');
}

export default defineConfig({
  resolve: {
    alias: { '@form2agent/box-editor': editor },
    dedupe: ['react', 'react-dom'],
  },
  esbuild: { jsx: 'automatic' },
  build: { sourcemap: false },
});
