// Avisos do manifesto remoto (no máximo 3 por abertura) e pedido de versão mínima.
import { AlertTriangle, Info, X } from 'lucide-react'
import { AnimatePresence, motion } from 'motion/react'
import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../core/api'
import { useApp } from '../core/appStore'
import { on } from '../core/bridge'
import type { Notice } from '../core/types'
import { useUpdates } from './updates'

export function Notices() {
  const { t } = useTranslation()
  const [messages, setMessages] = useState<Notice[]>([])
  const [needsUpdate, setNeedsUpdate] = useState<string | null>(null)

  useEffect(() => {
    const load = async () => {
      const data = await api.notices.startup().catch(() => null)
      if (!data) return
      useApp.getState().setDisabled(data.disabled)
      setMessages(data.messages)
      setNeedsUpdate(data.needs_update ? data.min_version : null)
    }
    void load()
    return on('manifest:ready', () => void load())
  }, [])

  const close = (id: string) => {
    void api.notices.seen(id)
    setMessages((list) => list.filter((m) => m.id !== id))
  }

  return (
    <div className="flex flex-col">
      {needsUpdate && (
        <Banner level="warning" onClose={() => setNeedsUpdate(null)} closeLabel={t('action.close')}>
          {t('notices.minVersion', { version: needsUpdate })}{' '}
          <button type="button" className="underline" onClick={() => void useUpdates.getState().check(true)}>
            {t('updates.checkNow')}
          </button>
        </Banner>
      )}
      <AnimatePresence initial={false}>
        {messages.map((message) => (
          <motion.div key={message.id} initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }}>
            <Banner level={message.level} onClose={() => close(message.id)} closeLabel={t('action.close')}>
              {message.text}
              {message.url && (
                <button type="button" className="ml-2 underline" onClick={() => void api.app.openUrl(message.url!)}>
                  {t('notices.more')}
                </button>
              )}
            </Banner>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  )
}

function Banner({ level, children, onClose, closeLabel }: { level: 'info' | 'warning'; children: React.ReactNode; onClose: () => void; closeLabel: string }) {
  const Icon = level === 'warning' ? AlertTriangle : Info
  const tone = level === 'warning' ? 'border-warning/30 bg-warning/10 text-warning' : 'border-info/30 bg-info/10 text-info'
  return (
    <div className={`flex items-center gap-3 border-b px-4 py-2 text-[13px] ${tone}`}>
      <Icon size={15} className="flex-none" />
      <div className="flex-1 text-text">{children}</div>
      <button type="button" aria-label={closeLabel} onClick={onClose} className="text-muted hover:text-text">
        <X size={14} />
      </button>
    </div>
  )
}
