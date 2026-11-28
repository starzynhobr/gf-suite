// Tooltip de item no estilo do jogo (nome na cor da qualidade, atributos, descrição em amarelo),
// com os dados do pacote. Qualquer ferramenta usa: <ItemTooltip id={…}>{gatilho}</ItemTooltip>.
import type { ReactElement, ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { Tooltip, TooltipContent, TooltipTrigger } from '@/components/ui/overlay'
import { useItem } from '../game/itemCache'
import { formatNumber } from '../i18n'
import { qualityVar } from '../theme/theme'
import { ItemIcon } from './ItemIcon'

const STAT_ORDER = ['pdef', 'mdef', 'str', 'vit', 'int', 'wil', 'agi'] as const

export function ItemTooltip({ id, children, extra }: { id: number; children: ReactElement; extra?: ReactNode }) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>{children}</TooltipTrigger>
      <TooltipContent side="right" align="start">
        <ItemCard id={id} extra={extra} />
      </TooltipContent>
    </Tooltip>
  )
}

export function ItemCard({ id, extra }: { id: number; extra?: ReactNode }) {
  const { t } = useTranslation()
  const item = useItem(id)
  if (!item) {
    return <div className="game-tip relative w-72 rounded border border-tip-border bg-tip-bg p-4 text-xs text-tip-text-2">…</div>
  }
  const color = qualityVar(item.q)
  const stats = STAT_ORDER.filter((key) => item.stats[key])
  return (
    <div className="game-tip pointer-events-none relative w-80 rounded border border-tip-border bg-tip-bg px-4 py-3.5 text-xs leading-relaxed text-tip-text shadow-float">
      <div className="mb-2 flex items-start gap-2.5">
        <ItemIcon item={item.id} size={32} className="flex-none" />
        <div className="flex-1 text-sm leading-snug" style={{ color }}>
          {item.name}
        </div>
        <span className="text-[11px]" style={{ color }}>
          [ID:{item.id}]
        </span>
      </div>
      <div className="mb-1.5 text-tip-text-2">
        {t(`itemType.${item.type}`, { defaultValue: t('itemType.other', { id: item.type }) })} ·{' '}
        <span style={{ color }}>{t(`quality.${item.q}`)}</span>
      </div>
      {stats.map((key) => (
        <div key={key}>
          {t(`stat.${key}`)} +{formatNumber(item.stats[key] ?? 0)}
        </div>
      ))}
      {item.dur > 0 && <div>{t('stat.durability', { value: item.dur })}</div>}
      {item.lvl > 0 && <div>{t('stat.level', { value: item.lvl })}</div>}
      {item.classes.length > 0 && <div className="text-tip-text-2">{item.classes.join(' / ')}</div>}
      {item.desc && <div className="mt-2 whitespace-pre-line text-tip-flavor">{item.desc}</div>}
      {(item.recipes > 0 || item.used_in > 0) && (
        <div className="mt-2 text-tip-link">
          {[
            item.recipes > 0 ? t('item.recipes', { count: item.recipes }) : null,
            item.used_in > 0 ? t('item.usedIn', { count: item.used_in }) : null,
          ]
            .filter(Boolean)
            .join(' · ')}
        </div>
      )}
      {extra}
    </div>
  )
}
