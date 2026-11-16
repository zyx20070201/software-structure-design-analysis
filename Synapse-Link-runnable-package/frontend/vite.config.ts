import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'node:path';

// https://vitejs.dev/config/
export default defineConfig({
  plugins: [react()],
  build: {
    rolldownOptions: {
      output: {
        // BlockSuite's DI container derives service identifiers from
        // constructor names. Production minification can anonymize those
        // classes and break the editor at runtime with
        // "Input is not a service identifier".
        minify: {
          compress: {
            keepNames: {
              function: true,
              class: true
            }
          },
          mangle: {
            keepNames: {
              function: true,
              class: true
            }
          }
        }
      }
    }
  },
  resolve: {
    dedupe: [
      'yjs',
      'lit',
      '@lit/reactive-element',
      'lit-element',
      'lit-html',
      '@blocksuite/global',
      '@blocksuite/store',
      '@blocksuite/block-std',
      '@blocksuite/blocks',
      '@blocksuite/affine-components',
      '@blocksuite/affine-model',
      '@blocksuite/affine-shared',
      '@blocksuite/inline',
      '@blocksuite/presets'
    ],
    alias: {
      '@react-chat': path.resolve(__dirname, '../React-Chat/src'),
      react: path.resolve(__dirname, 'node_modules/react'),
      'react-dom': path.resolve(__dirname, 'node_modules/react-dom'),
      'react/jsx-runtime': path.resolve(__dirname, 'node_modules/react/jsx-runtime.js'),
      'react/jsx-dev-runtime': path.resolve(__dirname, 'node_modules/react/jsx-dev-runtime.js'),
      'react-dom/client': path.resolve(__dirname, 'node_modules/react-dom/client.js'),
      'gl-bench': 'gl-bench/dist/gl-bench.module.js'
    }
  },
  server: {
    fs: {
      allow: [
        path.resolve(__dirname),
        path.resolve(__dirname, '../React-Chat')
      ]
    },
    proxy: {
      '/api': {
        target: process.env.VITE_DEV_API_TARGET || 'http://127.0.0.1:3001',
        changeOrigin: true
      }
    }
  },
  optimizeDeps: {
    include: [
      'mermaid',
      'dayjs',
      'extend',
      'lodash.chunk',
      'lodash.clonedeep',
      'lodash.ismatch',
      'lodash.merge',
      'lodash.mergewith'
    ]
  }
});
