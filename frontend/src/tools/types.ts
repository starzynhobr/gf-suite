import type { LucideIcon } from 'lucide-react'
import type { ComponentType } from 'react'

/**
 * Uma ferramenta da suíte. O `id` é o mesmo do backend (backend/gf_suite/tools/<id>) e do
 * namespace de traduções (i18n/locales/<idioma>/<id>.json, quando houver).
 * Só entra no registro o que já existe: a barra não anuncia ferramentas futuras.
 */
export interface ToolDefinition {
  id: string
  path: string
  icon: LucideIcon
  /** Carregada sob demanda: cada ferramenta vira um pedaço separado do build. */
  load: () => Promise<{ default: ComponentType }>
  /** Usa os dados do jogo (pacote de dados)? */
  needsData?: boolean
}
