// Ícone de item recortado da folha do pacote de dados (32×32 ampliado sem borrar).
import { useIconSprite } from '../game/itemCache'
import { cn } from '../lib/utils'

const ICON = 32
const SHEET_COLUMNS = 32

export function ItemIcon({ item, size = 40, className }: { item: number; size?: number; className?: string }) {
  const sprite = useIconSprite(item)
  if (!sprite) return <span className={cn('block rounded bg-raised', className)} style={{ width: size, height: size }} />
  const scale = size / ICON
  return (
    <span
      aria-hidden="true"
      className={cn('pixelated block rounded', className)}
      style={{
        width: size,
        height: size,
        backgroundImage: `url(${sprite.sheet})`,
        backgroundSize: `${SHEET_COLUMNS * ICON * scale}px auto`,
        backgroundPosition: `-${sprite.x * ICON * scale}px -${sprite.y * ICON * scale}px`,
        backgroundRepeat: 'no-repeat',
      }}
    />
  )
}
