import type { Theme } from '../core/types'

/** Temas na ordem do menu. Novo tema: bloco em tokens.css + aqui + backend (api/app.py THEMES) + i18n. */
export const THEMES: Theme[] = ['dark', 'light', 'violet', 'pink', 'crimson']

/** Cor de amostra de cada tema no seletor (a de destaque do próprio tema). */
const SWATCH: Record<Theme, string> = {
  dark: '#8b5cf6',
  light: '#6d3fe0',
  violet: '#a374ff',
  pink: '#ff5fa8',
  crimson: '#e11d2e',
}

export const themeSwatch = (theme: Theme): string => SWATCH[theme]

export function applyTheme(theme: Theme): void {
  document.documentElement.dataset.theme = THEMES.includes(theme) ? theme : 'dark'
}

/** Cor (variável CSS) da qualidade de um item, 0..7. */
export const qualityVar = (q: number): string => `var(--q${Math.max(0, Math.min(7, q))})`
