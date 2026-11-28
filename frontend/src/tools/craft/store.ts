// Estado da calculadora: o plano (alvos, o que tenho, escolhas) é salvo no Python a cada
// mudança (com atraso curto); filtros do catálogo ficam só na sessão.
import { create } from 'zustand'
import { craftApi, type CatalogFilters, type CraftState } from './api'

export const MAX_QTY = 9999

interface CraftStore extends CraftState {
  loaded: boolean
  active: number | null
  filters: CatalogFilters
  hydrate: (state: CraftState) => void
  toggleTarget: (id: number) => void
  setQty: (id: number, qty: number) => void
  removeTarget: (id: number) => void
  clearTargets: () => void
  setActive: (id: number) => void
  setOwned: (id: number, qty: number) => void
  setChoice: (id: number, index: number) => void
  toggleAsBase: (id: number) => void
  setFilters: (patch: Partial<CatalogFilters>) => void
}

export const useCraft = create<CraftStore>((set, get) => ({
  targets: [],
  owned: {},
  choices: {},
  as_base: [],
  loaded: false,
  active: null,
  filters: { qualities: [7, 6], sort: 'level' },
  hydrate: (state) => set({ ...state, loaded: true, active: state.targets[0]?.[0] ?? null }),
  toggleTarget: (id) => {
    const { targets, active } = get()
    if (targets.some(([t]) => t === id)) {
      const rest = targets.filter(([t]) => t !== id)
      set({ targets: rest, active: active === id ? (rest[0]?.[0] ?? null) : active })
    } else {
      set({ targets: [...targets, [id, 1]], active: id })
    }
  },
  setQty: (id, qty) =>
    set({ targets: get().targets.map(([t, q]) => (t === id ? [t, Math.max(1, Math.min(MAX_QTY, qty || 1))] : [t, q])) }),
  removeTarget: (id) => {
    const rest = get().targets.filter(([t]) => t !== id)
    set({ targets: rest, active: get().active === id ? (rest[0]?.[0] ?? null) : get().active })
  },
  clearTargets: () => set({ targets: [], active: null }),
  setActive: (id) => set({ active: id }),
  setOwned: (id, qty) => {
    const owned = { ...get().owned }
    if (qty > 0) owned[id] = qty
    else delete owned[id]
    set({ owned })
  },
  setChoice: (id, index) => set({ choices: { ...get().choices, [id]: index } }),
  toggleAsBase: (id) => {
    const current = get().as_base
    set({ as_base: current.includes(id) ? current.filter((x) => x !== id) : [...current, id] })
  },
  setFilters: (patch) => set({ filters: { ...get().filters, ...patch } }),
}))

export const planState = (s: CraftState): CraftState => ({
  targets: s.targets,
  owned: s.owned,
  choices: s.choices,
  as_base: s.as_base,
})

let saveTimer: ReturnType<typeof setTimeout> | undefined
useCraft.subscribe((state, previous) => {
  if (!state.loaded) return
  if (
    state.targets === previous.targets &&
    state.owned === previous.owned &&
    state.choices === previous.choices &&
    state.as_base === previous.as_base
  )
    return
  clearTimeout(saveTimer)
  saveTimer = setTimeout(() => void craftApi.saveState(planState(state)), 400)
})
