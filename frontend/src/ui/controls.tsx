// Peças de layout compartilhadas. Controles (botão, select, switch…) ficam em
// components/ui (shadcn/ui) para o visual ser igual em todas as ferramentas.
import type { ReactNode } from 'react'

export function SectionTitle({ children, aside }: { children: ReactNode; aside?: ReactNode }) {
  return (
    <div className="flex items-baseline justify-between gap-3">
      <h2 className="m-0 text-[15px] font-semibold text-text">{children}</h2>
      {aside && <div className="text-xs text-muted">{aside}</div>}
    </div>
  )
}

export function EmptyState({ title, children }: { title: string; children?: ReactNode }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 px-6 py-10 text-center">
      <div className="text-sm font-medium text-text-2">{title}</div>
      {children && <div className="max-w-sm text-xs text-muted">{children}</div>}
    </div>
  )
}
