import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { lazy, Suspense, useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { HashRouter, Navigate, Route, Routes } from 'react-router'
import { Toaster } from 'sonner'
import { TooltipProvider } from '@/components/ui/overlay'
import { api } from '../core/api'
import { isDisabled, useApp } from '../core/appStore'
import { waitForBridge } from '../core/bridge'
import { DataGate, DataUpdates } from '../shell/DataGate'
import { Notices } from '../shell/Notices'
import { TopBar } from '../shell/TopBar'
import { UpdateHost } from '../shell/updates'
import { DEFAULT_TOOL, TOOLS } from '../tools/registry'
import type { ToolDefinition } from '../tools/types'
import { EmptyState } from '../ui/controls'

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
})

export default function App() {
  const { t } = useTranslation()
  const [bridge, setBridge] = useState<'waiting' | 'ok' | 'missing'>('waiting')
  const info = useApp((s) => s.info)

  useEffect(() => {
    void waitForBridge().then(async (ok) => {
      if (!ok) return setBridge('missing')
      useApp.getState().setInfo(await api.app.info())
      setBridge('ok')
    })
  }, [])

  if (bridge === 'missing') {
    return (
      <div className="flex h-full items-center justify-center">
        <EmptyState title={t('app.noBridgeTitle')}>{t('app.noBridgeBody')}</EmptyState>
      </div>
    )
  }
  if (bridge === 'waiting' || !info) return <div className="h-full bg-bg" />

  const lightToasts = info.settings.theme === 'light'
  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider delayDuration={120} skipDelayDuration={60}>
        <HashRouter>
          <div className="flex h-full flex-col">
            <TopBar />
            <Notices />
            <main className="flex min-h-0 flex-1">
              <Routes>
                {TOOLS.map((tool) => (
                  <Route key={tool.id} path={`${tool.path}/*`} element={<ToolPage tool={tool} />} />
                ))}
                <Route path="*" element={<Navigate to={DEFAULT_TOOL.path} replace />} />
              </Routes>
            </main>
          </div>
          <UpdateHost />
          <DataUpdates />
          <Toaster theme={lightToasts ? 'light' : 'dark'} position="bottom-right" richColors />
        </HashRouter>
      </TooltipProvider>
    </QueryClientProvider>
  )
}

function ToolPage({ tool }: { tool: ToolDefinition }) {
  const { t } = useTranslation()
  const disabled = useApp((s) => s.disabled)
  const Page = useMemo(() => lazy(tool.load), [tool])
  if (isDisabled(disabled, tool.id)) {
    return <EmptyState title={t('nav.disabled')}>{t('nav.disabledBody')}</EmptyState>
  }
  const page = (
    <Suspense fallback={<div className="flex flex-1 items-center justify-center text-sm text-muted">{t('data.loading')}</div>}>
      <Page />
    </Suspense>
  )
  return tool.needsData ? <DataGate>{page}</DataGate> : page
}
