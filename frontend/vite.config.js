import { readFileSync } from 'node:fs'
import { URL } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

const file = new URL('../Results/evaluation-output/per_class_accuracy.txt', import.meta.url)
const results = readFileSync(file, 'utf8').trim().split(/\r?\n/).map(line => {
  const [symbol, score] = line.split(': ')
  return { symbol, score: Number(score) }
})

if (new Set(results.map(row => row.symbol)).size !== 28 ||
    results.some(({ score }) => !Number.isFinite(score) || score < 0 || score > 1)) {
  throw new Error('Expected one accuracy value for each of the 28 ASL classes')
}

export default defineConfig({
  plugins: [react()],
  define: { 'import.meta.env.ASL_RESULTS': JSON.stringify(results) },
})
