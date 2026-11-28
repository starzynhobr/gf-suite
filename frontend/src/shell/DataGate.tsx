// Ferramentas que usam dados do jogo só abrem com um pacote de dados válido. Quando o
// manifesto traz um pacote novo, o Python baixa em segundo plano e avisa aqui.
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { PackageX } from 'lucide-react'
import { useEffect, type ReactNode } from 'react'
import { useTranslation } from 'react-i18next'
import { toast } from 'sonner'
import { api } from '../core/api'
import { on } from '../core/bridge'
import type { DataStatus } from '../core/types'
import { clearItemCache } from '../game/itemCache'

export function useDataStatus() {
  return useQuery({ queryKey: ['game', 'status'], queryFn: api.game.status, staleTime: Infinity })
}

/** Ouve o download de pacotes novos (montado uma vez na casca). */
export function DataUpdates() {
  const { t } = useTranslation()
  const queryClient = useQueryClient()
  useEffect(() => {
    const offs = [
      on('data:downloading', (version) => toast.loading(t('data.downloading', { version: String(version) }), { id: 'datapack' })),
      on('data:updated', (status) => {
        clearItemCache()
        void queryClient.invalidateQueries()
        toast.success(t('data.updated', { version: (status as DataStatus).version ?? '' }), { id: 'datapack' })
      }),
      on('data:error', () => toast.dismiss('datapack')),
    ]
    return () => offs.forEach((off) => off())
  }, [queryClient, t])
  return null
}

export function DataGate({ children }: { children: ReactNode }) {
  const { t } = useTranslation()
  const status = useDataStatus()
  if (status.isLoading) {
    return <div className="flex flex-1 items-center justify-center text-sm text-muted">{t('data.loading')}</div>
  }
  if (status.data?.ready) return <>{children}</>
  return (
    <div className="flex flex-1 items-center justify-center p-8">
      <div className="flex max-w-md flex-col items-center gap-3 rounded-2xl border border-line bg-surface p-8 text-center">
        <PackageX size={40} className="text-danger" />
        <div className="text-lg font-semibold">{t('data.missingTitle')}</div>
        <div className="text-sm text-text-2">{t('data.missingBody')}</div>
      </div>
    </div>
  )
}
