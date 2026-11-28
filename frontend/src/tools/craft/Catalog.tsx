// Catálogo: filtros (nome/ID, qualidade, parte, classe, nível) e grade virtualizada de ícones.
import { keepPreviousData, useQuery } from '@tanstack/react-query'
import { useVirtualizer } from '@tanstack/react-virtual'
import { Search } from 'lucide-react'
import { useEffect, useMemo, useRef, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../../core/api'
import { qualityVar } from '../../theme/theme'
import { Input, NumberField } from '@/components/ui/input'
import { ToggleChip, ToggleGroup } from '@/components/ui/primitives'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { ItemTile } from '../../ui/ItemTile'
import { craftApi } from './api'
import { useCraft } from './store'

const COLUMNS = 6
const ROW_HEIGHT = 54

// Partes agrupadas como o jogo mostra; os ids são a coluna 10 do C_Item.ini.
export const SLOT_GROUPS: { key: string; types: number[] }[] = [
  { key: 'head', types: [1] },
  { key: 'body', types: [2] },
  { key: 'legs', types: [3] },
  { key: 'hands', types: [4] },
  { key: 'feet', types: [5] },
  { key: 'weapon', types: [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 54, 55, 56, 59, 60] },
  { key: 'offhand', types: [17, 18] },
  { key: 'accessory', types: [6] },
]

export function Catalog() {
  const { t } = useTranslation('craft')
  const filters = useCraft((s) => s.filters)
  const setFilters = useCraft((s) => s.setFilters)
  const targets = useCraft((s) => s.targets)
  const toggleTarget = useCraft((s) => s.toggleTarget)
  const [query, setQuery] = useState(filters.query ?? '')

  useEffect(() => {
    const timer = setTimeout(() => setFilters({ query }), 200)
    return () => clearTimeout(timer)
  }, [query, setFilters])

  const meta = useQuery({ queryKey: ['game', 'meta'], queryFn: api.game.meta, staleTime: Infinity })
  const catalog = useQuery({
    queryKey: ['craft', 'catalog', filters],
    queryFn: () => craftApi.catalog(filters),
    placeholderData: keepPreviousData,
  })

  const items = catalog.data?.items ?? []
  const rows = useMemo(() => {
    const result: (typeof items)[] = []
    for (let i = 0; i < items.length; i += COLUMNS) result.push(items.slice(i, i + COLUMNS))
    return result
  }, [items])
  const selected = useMemo(() => new Set(targets.map(([id]) => id)), [targets])

  const scroller = useRef<HTMLDivElement>(null)
  const virtual = useVirtualizer({ count: rows.length, getScrollElement: () => scroller.current, estimateSize: () => ROW_HEIGHT, overscan: 6 })

  return (
    <aside className="flex w-[352px] flex-none flex-col gap-3 border-r border-line bg-surface p-4">
      <label className="relative">
        <span className="sr-only">{t('catalog.search')}</span>
        <Search size={15} className="pointer-events-none absolute top-1/2 left-3 -translate-y-1/2 text-muted" />
        <Input type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder={t('catalog.searchPlaceholder')} className="h-10 pl-9" />
      </label>

      <FilterGroup label={t('catalog.quality')}>
        <ToggleGroup
          type="multiple"
          value={(filters.qualities ?? []).map(String)}
          onValueChange={(values) => setFilters({ qualities: values.map(Number) })}
          className="flex flex-wrap gap-1.5"
        >
          {(meta.data?.qualities ?? [])
            .filter((q) => q.id >= 2)
            .map((q) => (
              <ToggleChip key={q.id} value={String(q.id)} dot={qualityVar(q.id)}>
                {t(`quality.${q.id}`, { ns: 'common' })}
              </ToggleChip>
            ))}
        </ToggleGroup>
      </FilterGroup>

      <FilterGroup label={t('catalog.slot')}>
        <ToggleGroup
          type="multiple"
          value={SLOT_GROUPS.filter((g) => g.types.every((type) => filters.types?.includes(type))).map((g) => g.key)}
          onValueChange={(keys) => setFilters({ types: SLOT_GROUPS.filter((g) => keys.includes(g.key)).flatMap((g) => g.types) })}
          className="flex flex-wrap gap-1.5"
        >
          {SLOT_GROUPS.map((group) => (
            <ToggleChip key={group.key} value={group.key}>
              {t(`slot.${group.key}`)}
            </ToggleChip>
          ))}
        </ToggleGroup>
      </FilterGroup>

      <div className="grid grid-cols-[1fr_auto] items-end gap-2">
        <div className="flex min-w-0 flex-col gap-1.5">
          <span className="text-xs text-text-2">{t('catalog.class')}</span>
          <Select
            value={filters.lineages?.[0] != null ? String(filters.lineages[0]) : 'all'}
            onValueChange={(value) => setFilters({ lineages: value === 'all' ? [] : [Number(value)] })}
          >
            <SelectTrigger aria-label={t('catalog.class')}>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">{t('catalog.allClasses')}</SelectItem>
              {(meta.data?.lineages ?? []).map((lineage) => (
                <SelectItem key={lineage.id} value={String(lineage.id)}>
                  {lineage.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
        <div className="flex flex-col gap-1.5">
          <span className="text-xs text-text-2">{t('catalog.level')}</span>
          <div className="flex items-center gap-1">
            <NumberField
              label={t('catalog.levelMin')}
              decrementLabel={t('number.less', { ns: 'common' })}
              incrementLabel={t('number.more', { ns: 'common' })}
              className="w-[74px]"
              max={200}
              value={filters.level_min ?? null}
              placeholder={String(meta.data?.level_range[0] ?? 1)}
              onChange={(value) => setFilters({ level_min: value ?? undefined })}
            />
            <span className="text-muted">–</span>
            <NumberField
              label={t('catalog.levelMax')}
              decrementLabel={t('number.less', { ns: 'common' })}
              incrementLabel={t('number.more', { ns: 'common' })}
              className="w-[74px]"
              max={200}
              value={filters.level_max ?? null}
              placeholder={String(meta.data?.level_range[1] ?? 100)}
              onChange={(value) => setFilters({ level_max: value ?? undefined })}
            />
          </div>
        </div>
      </div>

      <div className="flex items-center justify-between gap-2 text-xs text-muted">
        <span>{t('catalog.count', { count: catalog.data?.total ?? 0 })}</span>
        <Select value={filters.sort ?? 'level'} onValueChange={(value) => setFilters({ sort: value as 'level' | 'name' | 'quality' })}>
          <SelectTrigger aria-label={t('catalog.sort')} className="h-7 w-auto gap-1.5 px-2 text-xs">
            <SelectValue />
          </SelectTrigger>
          <SelectContent align="end">
            <SelectItem value="level">{t('catalog.sortLevel')}</SelectItem>
            <SelectItem value="quality">{t('catalog.sortQuality')}</SelectItem>
            <SelectItem value="name">{t('catalog.sortName')}</SelectItem>
          </SelectContent>
        </Select>
      </div>

      <div ref={scroller} className="-mx-1 min-h-0 flex-1 overflow-auto px-1">
        <div className="relative w-full" style={{ height: virtual.getTotalSize() }}>
          {virtual.getVirtualItems().map((row) => (
            <div
              key={row.key}
              className="absolute top-0 left-0 grid w-full grid-cols-6 justify-items-center pt-2"
              style={{ transform: `translateY(${row.start}px)`, height: ROW_HEIGHT }}
            >
              {rows[row.index].map((item) => (
                <ItemTile
                  key={item.id}
                  item={item.id}
                  checked={selected.has(item.id)}
                  onClick={() => toggleTarget(item.id)}
                />
              ))}
            </div>
          ))}
        </div>
      </div>
    </aside>
  )
}

function FilterGroup({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-1.5">
      <span className="text-xs text-text-2">{label}</span>
      <div className="flex flex-wrap gap-1.5">{children}</div>
    </div>
  )
}
