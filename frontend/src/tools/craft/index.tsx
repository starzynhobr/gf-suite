// Calculadora de craft: catálogo (esquerda) · lista + receita (centro) · materiais (direita).
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { useEffect } from 'react'
import { useShallow } from 'zustand/react/shallow'
import { craftApi } from './api'
import { Catalog } from './Catalog'
import { CraftList } from './CraftList'
import { Materials } from './Materials'
import { RecipeView } from './RecipeView'
import { planState, useCraft } from './store'

export default function CraftPage() {
  const loaded = useCraft((s) => s.loaded)
  useEffect(() => {
    if (!loaded) void craftApi.loadState().then((state) => useCraft.getState().hydrate(state))
  }, [loaded])

  const state = useCraft(useShallow(planState))
  const plan = useQuery({
    queryKey: ['craft', 'plan', state],
    queryFn: () => craftApi.plan(state),
    enabled: loaded,
    placeholderData: keepPreviousData,
  })

  return (
    <div className="flex min-h-0 flex-1">
      <Catalog />
      <section className="flex min-w-0 flex-1 flex-col gap-4 overflow-hidden p-5">
        <CraftList />
        <RecipeView plan={plan.data} />
      </section>
      <Materials plan={plan.data} />
    </div>
  )
}
