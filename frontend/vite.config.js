import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'
import JavaScriptObfuscator from 'javascript-obfuscator'

function obfuscateAppBundle() {
  return {
    name: 'edugest-obfuscate-app-bundle',
    apply: 'build',
    enforce: 'post',
    renderChunk(code, chunk) {
      // Ofusca apenas o codigo proprio da aplicacao (mantem vendor rapido e estavel)
      if (!chunk.fileName.endsWith('.js') || chunk.fileName.includes('vendor')) {
        return null
      }
      const result = JavaScriptObfuscator.obfuscate(code, {
        compact: true,
        controlFlowFlattening: false,
        deadCodeInjection: false,
        identifierNamesGenerator: 'hexadecimal',
        renameGlobals: false,
        rotateStringArray: true,
        selfDefending: false,
        shuffleStringArray: true,
        splitStrings: true,
        splitStringsChunkLength: 10,
        stringArray: true,
        stringArrayEncoding: ['base64'],
        stringArrayThreshold: 0.75,
        unicodeEscapeSequence: false,
      })
      return {
        code: result.getObfuscatedCode(),
        map: null,
      }
    },
  }
}

export default defineConfig({
  plugins: [vue(), obfuscateAppBundle()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  esbuild: {
    drop: ['console', 'debugger'],
    legalComments: 'none',
  },
  build: {
    sourcemap: false,
    minify: 'esbuild',
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes('node_modules')) {
            return 'vendor'
          }
        },
      },
    },
  },
  server: {
    port: 5174,
    host: true,
  },
})
