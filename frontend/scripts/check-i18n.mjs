// Confere que todos os idiomas têm exatamente as mesmas chaves que o pt-BR (texto-fonte).
// Chaves de plural ("_one"/"_other") também precisam existir em todos os idiomas.
import { readdirSync, readFileSync } from 'node:fs'
import { join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('../src/i18n/locales/', import.meta.url))
const source = 'pt-BR'

function flatten(object, prefix = '') {
  return Object.entries(object).flatMap(([key, value]) =>
    value && typeof value === 'object' ? flatten(value, `${prefix}${key}.`) : [`${prefix}${key}`],
  )
}

const load = (language, file) => new Set(flatten(JSON.parse(readFileSync(join(root, language, file), 'utf8'))))
const languages = readdirSync(root).filter((name) => name !== source)
const files = readdirSync(join(root, source))
let problems = 0
for (const file of files) {
  const expected = load(source, file)
  for (const language of languages) {
    let actual
    try {
      actual = load(language, file)
    } catch {
      console.error(`✗ ${language}/${file} não existe`)
      problems += 1
      continue
    }
    for (const key of expected) if (!actual.has(key)) (problems += 1), console.error(`✗ ${language}/${file}: falta "${key}"`)
    for (const key of actual) if (!expected.has(key)) (problems += 1), console.error(`✗ ${language}/${file}: sobra "${key}"`)
  }
}
if (problems) process.exit(1)
console.log(`✓ i18n: ${files.length} namespaces × ${languages.length + 1} idiomas com as mesmas chaves`)
