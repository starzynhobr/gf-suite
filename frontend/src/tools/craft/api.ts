import { z } from 'zod'
import { call } from '../../core/api'

export const CraftStateSchema = z.object({
  targets: z.array(z.tuple([z.number(), z.number()])),
  owned: z.record(z.string(), z.number()),
  choices: z.record(z.string(), z.number()),
  as_base: z.array(z.number()),
})

const CatalogSchema = z.object({
  total: z.number(),
  items: z.array(z.object({ id: z.number(), q: z.number(), lvl: z.number(), type: z.number() })),
})

interface TreeShape {
  item: number
  qty: number
  recipes: number
  choice: number
  as_base?: boolean
  cycle?: boolean
  truncated?: boolean
  children?: TreeShape[]
}

const TreeNodeSchema: z.ZodType<TreeShape> = z.lazy(() =>
  z.object({
    item: z.number(),
    qty: z.number(),
    recipes: z.number(),
    choice: z.number(),
    as_base: z.boolean().optional(),
    cycle: z.boolean().optional(),
    truncated: z.boolean().optional(),
    children: z.array(TreeNodeSchema).optional(),
  }),
)

const PlanSchema = z.object({
  materials: z.array(z.object({ item: z.number(), need: z.number(), owned: z.number(), missing: z.number() })),
  intermediates: z.array(z.object({ item: z.number(), need: z.number(), owned: z.number(), craft: z.number() })),
  steps: z.array(z.object({ item: z.number(), count: z.number(), tier: z.number() })),
  trees: z.array(TreeNodeSchema),
  progress: z.number(),
  craft_seconds: z.number(),
})

export type CraftState = z.infer<typeof CraftStateSchema>
export type CatalogRow = z.infer<typeof CatalogSchema>['items'][number]
export type TreeNode = TreeShape
export type PlanResult = z.infer<typeof PlanSchema>

export interface CatalogFilters {
  query?: string
  qualities?: number[]
  types?: number[]
  lineages?: number[]
  level_min?: number
  level_max?: number
  sort?: 'level' | 'name' | 'quality'
}

export const craftApi = {
  catalog: (filters: CatalogFilters) => call(CatalogSchema, 'craft', 'catalog', filters),
  plan: (state: CraftState) => call(PlanSchema, 'craft', 'plan', state),
  loadState: () => call(CraftStateSchema, 'craft', 'load_state'),
  saveState: (state: CraftState) => call(CraftStateSchema, 'craft', 'save_state', state),
}
