// Lista de craft: os alvos escolhidos, com quantidade; clicar mostra a receita do alvo.
import { Trash2, X } from 'lucide-react'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'
import { NumberField } from '@/components/ui/input'
import { cn } from '@/lib/utils'
import { SectionTitle } from '../../ui/controls'
import { ItemTile } from '../../ui/ItemTile'
import { MAX_QTY, useCraft } from './store'

export function CraftList() {
  const { t } = useTranslation('craft')
  const targets = useCraft((s) => s.targets)
  const active = useCraft((s) => s.active)
  const { setActive, setQty, removeTarget, clearTargets } = useCraft.getState()

  return (
    <section className="flex flex-col gap-3" aria-labelledby="craft-list">
      <SectionTitle
        aside={
          targets.length > 0 && (
            <Button variant="ghost" size="sm" className="h-7 px-2 hover:text-danger" onClick={clearTargets}>
              <Trash2 size={12} /> {t('list.clear')}
            </Button>
          )
        }
      >
        <span id="craft-list">{t('list.title')}</span>
      </SectionTitle>
      {targets.length === 0 ? (
        <div className="rounded-xl border border-dashed border-line px-4 py-5 text-center text-sm text-muted">{t('list.empty')}</div>
      ) : (
        <div className="flex flex-wrap gap-2.5">
          {targets.map(([id, qty]) => (
            <div
              key={id}
              className={cn(
                'group relative flex items-center gap-2.5 rounded-xl border p-2 transition',
                active === id ? 'border-accent bg-raised' : 'border-line bg-surface',
              )}
            >
              <ItemTile item={id} active={active === id} onClick={() => setActive(id)} />
              <NumberField
                size="sm"
                className="w-[86px]"
                min={1}
                max={MAX_QTY}
                value={qty}
                label={t('list.quantity')}
                decrementLabel={t('list.less')}
                incrementLabel={t('list.more')}
                onChange={(value) => setQty(id, value ?? 1)}
              />
              <button
                type="button"
                aria-label={t('list.remove')}
                onClick={() => removeTarget(id)}
                className="absolute -top-2 -right-2 hidden size-5 cursor-pointer items-center justify-center rounded-full border border-line bg-surface text-muted group-hover:flex hover:text-danger"
              >
                <X size={11} />
              </button>
            </div>
          ))}
        </div>
      )}
    </section>
  )
}
