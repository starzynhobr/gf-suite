// Materiais base somados de todos os alvos (precisa / tenho / falta), intermediários que
// já tenho e a ordem de fabricação.
import NumberFlow from '@number-flow/react'
import clsx from 'clsx'
import { Check, ClipboardCopy } from 'lucide-react'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { toast } from 'sonner'
import { getItem } from '../../game/itemCache'
import { formatNumber } from '../../i18n'
import { Button } from '@/components/ui/button'
import { NumberField } from '@/components/ui/input'
import { Checkbox } from '@/components/ui/primitives'
import { SectionTitle } from '../../ui/controls'
import { ItemTile } from '../../ui/ItemTile'
import type { PlanResult } from './api'
import { useCraft } from './store'

export function Materials({ plan }: { plan: PlanResult | undefined }) {
  const { t } = useTranslation('craft')
  const [onlyMissing, setOnlyMissing] = useState(false)
  const owned = useCraft((s) => s.owned)
  const setOwned = useCraft((s) => s.setOwned)
  const materials = (plan?.materials ?? []).filter((row) => !onlyMissing || row.missing > 0)
  const percent = Math.round((plan?.progress ?? 0) * 100)

  const copy = async () => {
    if (!plan) return
    const lines = plan.materials
      .filter((row) => row.missing > 0)
      .map((row) => `${formatNumber(row.missing)}× ${getItem(row.item)?.name ?? row.item}`)
    await navigator.clipboard.writeText(lines.join('\n'))
    toast.success(t('materials.copied'))
  }

  return (
    <aside className="flex w-[400px] flex-none flex-col gap-4 overflow-auto border-l border-line bg-surface p-5">
      <div className="flex flex-col gap-2">
        <SectionTitle aside={t('materials.gathered', { percent })}>{t('materials.title')}</SectionTitle>
        <div
          role="progressbar"
          aria-valuemin={0}
          aria-valuemax={100}
          aria-valuenow={percent}
          aria-label={t('materials.title')}
          className="h-2 overflow-hidden rounded-full bg-raised"
        >
          <div className="h-full rounded-full bg-success transition-all" style={{ width: `${percent}%` }} />
        </div>
        <label className="flex cursor-pointer items-center gap-2 text-xs text-text-2">
          <Checkbox checked={onlyMissing} onCheckedChange={(value) => setOnlyMissing(value === true)} />
          {t('materials.onlyMissing')}
        </label>
      </div>

      {materials.length === 0 ? (
        <div className="py-6 text-center text-sm text-muted">{plan?.materials.length ? t('materials.allDone') : t('materials.empty')}</div>
      ) : (
        <div className="grid grid-cols-4 gap-x-1 gap-y-4">
          {materials.map((row) => (
            <div key={row.item} className="flex flex-col items-center gap-1.5">
              <ItemTile item={row.item} badge={row.need} />
              <NumberField
                size="sm"
                className="w-[84px]"
                label={t('materials.ownedOf', { name: getItem(row.item)?.name ?? row.item })}
                decrementLabel={t('number.less', { ns: 'common' })}
                incrementLabel={t('number.more', { ns: 'common' })}
                value={owned[row.item] ?? null}
                placeholder="0"
                onChange={(value) => setOwned(row.item, value ?? 0)}
              />
              <span className={clsx('flex items-center gap-1 text-[11px] font-semibold', row.missing ? 'text-danger' : 'text-success')}>
                {row.missing ? (
                  t('materials.missing', { value: formatNumber(row.missing) })
                ) : (
                  <>
                    <Check size={11} /> ok
                  </>
                )}
              </span>
            </div>
          ))}
        </div>
      )}
      <p className="m-0 text-[11px] text-muted">{t('materials.hint')}</p>

      {plan && plan.intermediates.length > 0 && (
        <div className="flex flex-col gap-2">
          <h3 className="m-0 text-[13px] font-semibold text-text-2">{t('materials.intermediates')}</h3>
          <p className="m-0 text-[11px] text-muted">{t('materials.intermediatesHint')}</p>
          <div className="grid grid-cols-4 gap-x-1 gap-y-4">
            {plan.intermediates.map((row) => (
              <div key={row.item} className="flex flex-col items-center gap-1.5">
                <ItemTile item={row.item} badge={row.need} craftable />
                <NumberField
                  size="sm"
                  className="w-[84px]"
                  label={t('materials.ownedOf', { name: getItem(row.item)?.name ?? row.item })}
                  decrementLabel={t('number.less', { ns: 'common' })}
                  incrementLabel={t('number.more', { ns: 'common' })}
                  value={owned[row.item] ?? null}
                  placeholder="0"
                  onChange={(value) => setOwned(row.item, value ?? 0)}
                />
              </div>
            ))}
          </div>
        </div>
      )}

      {plan && plan.steps.length > 0 && (
        <div className="flex flex-col gap-2">
          <h3 className="m-0 text-[13px] font-semibold text-text-2">
            {t('materials.order')} <span className="font-normal text-muted">· <NumberFlow value={plan.steps.reduce((s, r) => s + r.count, 0)} /> {t('materials.crafts')}</span>
          </h3>
          <ol className="m-0 flex list-none flex-wrap items-center gap-x-1.5 gap-y-3 p-0">
            {plan.steps.map((step, index) => (
              <li key={step.item} className="flex items-center gap-1.5">
                {index > 0 && (
                  <span aria-hidden="true" className="text-muted">
                    ›
                  </span>
                )}
                <ItemTile item={step.item} badge={step.count} size="sm" />
              </li>
            ))}
          </ol>
        </div>
      )}

      <div className="mt-auto flex gap-2 pt-2">
        <Button variant="primary" className="flex-1" disabled={!plan?.materials.length} onClick={() => void copy()}>
          <ClipboardCopy size={15} /> {t('materials.copy')}
        </Button>
      </div>
    </aside>
  )
}
