// Estado global da casca: info do app, ajustes e funções desligadas pelo manifesto.
import { create } from 'zustand'
import { api } from './api'
import type { AppInfo, AppSettings } from './types'
import { applyTheme } from '../theme/theme'
import { changeLanguage } from '../i18n'
import { clearItemCache } from '../game/itemCache'
import { queryClient } from './queryClient'

interface AppState {
  info: AppInfo | null
  disabled: string[]
  setInfo: (info: AppInfo) => void
  setDisabled: (ids: string[]) => void
  updateSettings: (patch: Partial<AppSettings>) => Promise<void>
}

export const useApp = create<AppState>((set, get) => ({
  info: null,
  disabled: [],
  setInfo: (info) => {
    applyTheme(info.settings.theme)
    void changeLanguage(info.settings.language)
    set({ info })
  },
  setDisabled: (disabled) => set({ disabled }),
  updateSettings: async (patch) => {
    const current = get().info
    if (!current) return
    // Otimista: a interface muda na hora; o Python confirma (e valida) em seguida.
    const optimistic = { ...current.settings, ...patch }
    applyTheme(optimistic.theme)
    if (patch.language) void changeLanguage(patch.language)
    set({ info: { ...current, settings: optimistic } })
    const saved = await api.app.setSettings(patch)
    set((state) => (state.info ? { info: { ...state.info, settings: saved } } : state))
    if (patch.language && patch.language !== current.settings.language) {
      // Nomes, descrições e classes vêm do pacote no idioma escolhido: recarrega tudo.
      clearItemCache()
      await queryClient.invalidateQueries()
    }
  },
}))

export const isDisabled = (disabled: string[], feature: string) =>
  disabled.includes(feature) || disabled.includes(feature.split('.')[0])
