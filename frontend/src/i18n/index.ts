// Traduções: i18next com um namespace por área (common = casca, craft = calculadora…).
// Arquivos em locales/<idioma>/<namespace>.json; `npm run i18n:check` exige as mesmas
// chaves em todos os idiomas. Nomes vindos do jogo (itens, classes) não passam por aqui:
// chegam já no idioma do cliente.
//
// Ferramenta nova: crie locales/<idioma>/<id>.json e acrescente em RESOURCES.
import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import commonEn from './locales/en-US/common.json'
import craftEn from './locales/en-US/craft.json'
import commonEs from './locales/es-ES/common.json'
import craftEs from './locales/es-ES/craft.json'
import commonFr from './locales/fr-FR/common.json'
import craftFr from './locales/fr-FR/craft.json'
import commonPt from './locales/pt-BR/common.json'
import craftPt from './locales/pt-BR/craft.json'

export const LANGUAGES = [
  { code: 'pt-BR', label: 'Português (Brasil)' },
  { code: 'en-US', label: 'English' },
  { code: 'es-ES', label: 'Español' },
  { code: 'fr-FR', label: 'Français' },
] as const

export const RESOURCES = {
  'pt-BR': { common: commonPt, craft: craftPt },
  'en-US': { common: commonEn, craft: craftEn },
  'es-ES': { common: commonEs, craft: craftEs },
  'fr-FR': { common: commonFr, craft: craftFr },
}

void i18n.use(initReactI18next).init({
  resources: RESOURCES,
  lng: 'pt-BR',
  fallbackLng: 'pt-BR',
  defaultNS: 'common',
  ns: ['common', 'craft'],
  interpolation: { escapeValue: false },
  returnNull: false,
})

export async function changeLanguage(code: string): Promise<void> {
  const known = LANGUAGES.some((language) => language.code === code)
  const language = known ? code : 'pt-BR'
  document.documentElement.lang = language
  if (i18n.language !== language) await i18n.changeLanguage(language)
}

/** Número no formato do idioma atual (1.234 / 1,234). */
export const formatNumber = (value: number): string => value.toLocaleString(i18n.language || 'pt-BR')

export default i18n
