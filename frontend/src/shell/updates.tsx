// Atualizações: verificação ao abrir (1×/dia, se ligada), manual pelo menu, oferta com as
// notas traduzidas e instalação com progresso. Mesmo fluxo do STZ GF UI.
import { Download } from 'lucide-react'
import { useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { toast } from 'sonner'
import { create } from 'zustand'
import { api } from '../core/api'
import { on } from '../core/bridge'
import type { NotesPayload, UpdateCheck } from '../core/types'
import { Button } from '@/components/ui/button'
import { Dialog, DialogBody, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '@/components/ui/overlay'
import { ReleaseNotes } from '../ui/ReleaseNotes'
import i18n from '../i18n'

type Offer = Extract<UpdateCheck, { status: 'offer' }>

interface UpdatesState {
  offer: Offer | null
  progress: [number, number] | null
  installing: boolean
  notes: { title: string; notes: NotesPayload } | null
  check: (manual: boolean) => Promise<void>
  dismiss: () => void
  showReleaseNotes: () => Promise<void>
  showWhatsNew: () => Promise<void>
}

export const useUpdates = create<UpdatesState>((set) => ({
  offer: null,
  progress: null,
  installing: false,
  notes: null,
  check: async (manual) => {
    const t = i18n.t.bind(i18n)
    const result = await api.updates.check(manual).catch(() => null)
    if (!result) return
    if (result.status === 'offer') set({ offer: result })
    else if (manual && result.status === 'latest') toast.success(t('updates.latest', { version: result.current }))
    else if (manual && result.status === 'error') toast.error(t('updates.error'), { description: result.error })
  },
  dismiss: () => set({ offer: null, progress: null, installing: false }),
  showReleaseNotes: async () => {
    const notes = await api.app.releaseNotes()
    set({ notes: { title: i18n.t('updates.releaseNotes'), notes } })
  },
  showWhatsNew: async () => {
    const notes = await api.app.whatsNew().catch(() => null)
    if (notes?.releases.length) set({ notes: { title: i18n.t('updates.whatsNew'), notes } })
  },
}))

export function UpdateHost() {
  const { t } = useTranslation()
  const { offer, progress, installing, notes, dismiss } = useUpdates()

  useEffect(() => {
    void useUpdates.getState().showWhatsNew()
    void useUpdates.getState().check(false)
    const offs = [
      on('updates:progress', (payload) => useUpdates.setState({ progress: payload as [number, number] })),
      on('updates:installing', () => useUpdates.setState({ installing: true })),
      on('updates:error', (message) => {
        useUpdates.setState({ progress: null, installing: false })
        toast.error(t('updates.error'), { description: String(message) })
      }),
    ]
    return () => offs.forEach((off) => off())
  }, [t])

  const install = async () => {
    if (!offer) return
    useUpdates.setState({ progress: [0, 0] })
    await api.updates.install(offer.version)
  }
  const skip = async () => {
    if (offer) await api.updates.skip(offer.version)
    dismiss()
  }
  const percent = progress && progress[1] ? Math.round((progress[0] / progress[1]) * 100) : null

  return (
    <>
      <Dialog open={offer !== null} onOpenChange={(next) => !next && progress === null && dismiss()}>
        <DialogContent closeLabel={t('action.close')} showClose={progress === null} className="w-[560px]">
          <DialogHeader>
            <DialogTitle>{offer ? t('updates.available', { version: offer.version }) : ''}</DialogTitle>
          </DialogHeader>
          {offer && (
            <DialogBody>
              <div className="flex flex-col gap-4">
                <div className="text-xs text-muted">
                  {t('updates.fromTo', { current: offer.current, version: offer.version })}
                  {offer.beta && ` · ${t('settings.channel.beta')}`}
                  {!offer.verified && ` · ${t('updates.unverified')}`}
                </div>
                {offer.releases.length ? (
                  <ReleaseNotes notes={offer} />
                ) : (
                  <div className="whitespace-pre-line text-sm text-text-2">{offer.fallback_text}</div>
                )}
                {progress && (
                  <div className="h-2 overflow-hidden rounded-full bg-raised">
                    <div className="h-full bg-accent transition-all" style={{ width: `${percent ?? 5}%` }} />
                  </div>
                )}
              </div>
            </DialogBody>
          )}
          {offer && (
            <DialogFooter>
              {progress === null && (
                <>
                  <Button variant="ghost" onClick={() => void skip()}>
                    {t('updates.skip')}
                  </Button>
                  <Button onClick={dismiss}>{t('updates.later')}</Button>
                </>
              )}
              {offer.can_install ? (
                <Button variant="primary" disabled={progress !== null} onClick={() => void install()}>
                  <Download size={15} />
                  {installing ? t('updates.installing') : progress ? `${percent ?? '…'}%` : t('updates.install')}
                </Button>
              ) : (
                <Button variant="primary" onClick={() => void api.app.openUrl(offer.page_url)}>
                  {t('updates.openPage')}
                </Button>
              )}
            </DialogFooter>
          )}
        </DialogContent>
      </Dialog>
      <Dialog open={notes !== null} onOpenChange={(next) => !next && useUpdates.setState({ notes: null })}>
        <DialogContent closeLabel={t('action.close')}>
          <DialogHeader>
            <DialogTitle>{notes?.title ?? ''}</DialogTitle>
          </DialogHeader>
          <DialogBody>{notes && <ReleaseNotes notes={notes.notes} />}</DialogBody>
        </DialogContent>
      </Dialog>
    </>
  )
}
