// Barra superior: marca + ferramentas à esquerda, pílula STZ no centro, ajustes à direita.
import { NavLink } from 'react-router'
import { useTranslation } from 'react-i18next'
import { Badge } from '@/components/ui/primitives'
import { cn } from '@/lib/utils'
import { isDisabled, useApp } from '../core/appStore'
import { TOOLS } from '../tools/registry'
import { SettingsMenu } from './SettingsMenu'
import { StzPill } from './StzPill'

export function TopBar() {
  const { t } = useTranslation()
  const info = useApp((s) => s.info)
  const disabled = useApp((s) => s.disabled)
  return (
    <header className="grid h-14 flex-none grid-cols-[1fr_auto_1fr] items-center gap-4 border-b border-line bg-chrome px-4">
      <div className="flex min-w-0 items-center gap-4">
        <div className="flex items-center gap-2">
          <span className="flex size-7 items-center justify-center rounded-lg bg-accent text-xs font-bold text-on-accent">GF</span>
          <span className="text-[15px] font-semibold">Suite</span>
          {info?.channel === 'beta' && (
            <Badge tone="warning" className="uppercase">
              beta
            </Badge>
          )}
        </div>
        <nav aria-label={t('nav.tools')} className="flex min-w-0 gap-1 overflow-x-auto">
          {TOOLS.filter((tool) => !isDisabled(disabled, tool.id)).map((tool) => {
            const Icon = tool.icon
            return (
              <NavLink
                key={tool.id}
                to={tool.path}
                className={({ isActive }) =>
                  cn(
                    'flex h-9 cursor-pointer items-center gap-2 whitespace-nowrap rounded-lg px-3 text-[13px] transition',
                    isActive ? 'bg-selected font-medium text-text' : 'text-text-2 hover:bg-raised hover:text-text',
                  )
                }
              >
                <Icon size={15} />
                {t(`tools.${tool.id}`)}
              </NavLink>
            )
          })}
        </nav>
      </div>
      <StzPill />
      <div className="flex items-center justify-end gap-2">
        <SettingsMenu />
      </div>
    </header>
  )
}
