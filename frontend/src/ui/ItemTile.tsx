// Ícone de item clicável, com contador, marca de selecionado e ponto "fabricar".
import { Check } from 'lucide-react'
import type { ComponentProps } from 'react'
import { cn } from '@/lib/utils'
import { useItem } from '../game/itemCache'
import { formatNumber } from '../i18n'
import { ItemIcon } from './ItemIcon'
import { ItemTooltip } from './ItemTooltip'

interface Props extends Omit<ComponentProps<'button'>, 'id'> {
  item: number
  badge?: number | string | null
  checked?: boolean
  craftable?: boolean
  active?: boolean
  dimmed?: boolean
  size?: 'sm' | 'md' | 'lg'
  tooltip?: boolean
}

const BOX = { sm: 'size-10', md: 'size-11', lg: 'size-14' }
const ICON = { sm: 32, md: 40, lg: 48 }

function TileButton({ item, badge, checked, craftable, active, dimmed, size = 'md', className, tooltip: _tooltip, ...rest }: Props) {
  const detail = useItem(item)
  return (
    <button
      type="button"
      aria-label={detail ? `${badge != null ? `${badge}× ` : ''}${detail.name}` : String(item)}
      className={cn(
        'relative flex flex-none cursor-pointer items-center justify-center rounded-md border bg-bg transition',
        'hover:border-accent focus-visible:border-accent focus-visible:outline-none',
        active ? 'border-accent ring-2 ring-accent/40' : 'border-line',
        dimmed && 'opacity-50',
        BOX[size],
        className,
      )}
      {...rest}
    >
      <ItemIcon item={item} size={ICON[size]} />
      {craftable && <span className="absolute -top-1 -left-1 size-2.5 rounded-full border-2 border-surface bg-info" />}
      {checked && (
        <span className="absolute -top-1 -right-1 flex size-4 items-center justify-center rounded-full bg-success text-bg">
          <Check size={11} strokeWidth={3} />
        </span>
      )}
      {badge != null && badge !== '' && (
        <span className="tabular absolute -right-1.5 -bottom-1.5 min-w-5 rounded-md border border-line bg-bg px-1 text-center text-[11px] leading-4 font-semibold text-text">
          {typeof badge === 'number' ? formatNumber(badge) : badge}
        </span>
      )}
    </button>
  )
}

export function ItemTile(props: Props) {
  if (props.tooltip === false) return <TileButton {...props} />
  return (
    <ItemTooltip id={props.item}>
      <TileButton {...props} />
    </ItemTooltip>
  )
}
