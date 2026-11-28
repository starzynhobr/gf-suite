// Pílula STZ Labs no centro da barra superior: abre o cartão com site, GitHub, Discord e
// quem ajudou a construir (Pessoas / Por versão). A lista vem do contributors.json do
// repositório, atualizada pelo manifesto sem lançar versão (backend/gf_suite/core/contributors.py).
import NumberFlow from '@number-flow/react'
import { useQuery } from '@tanstack/react-query'
import { ChevronRight, ExternalLink, Lightbulb } from 'lucide-react'
import { AnimatePresence, LayoutGroup, motion } from 'motion/react'
import { useEffect, useMemo, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { api } from '../core/api'
import { on } from '../core/bridge'
import type { Contributor } from '../core/types'
import { compareVersions } from '../core/versions'
import logoUrl from '../assets/stz-labs.svg'
import markUrl from '../assets/stz-mark.svg'
import { Button } from '@/components/ui/button'
import { Popover, PopoverContent, PopoverTrigger } from '@/components/ui/overlay'
import { Badge, Tabs, TabsList, TabsTrigger } from '@/components/ui/primitives'

const TAG_TONE = { ideas: 'warning', qa: 'success', data: 'info', design: 'accent', code: 'info', translation: 'accent' } as const

export function StzPill() {
  const { t } = useTranslation()
  const [open, setOpen] = useState(false)
  const about = useQuery({ queryKey: ['about'], queryFn: api.about.info, staleTime: Infinity })
  useEffect(() => on('about:contributors', () => void about.refetch()), [about])
  const info = about.data
  const go = (url: string) => {
    void api.app.openUrl(url)
    setOpen(false)
  }
  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <motion.button
          type="button"
          whileHover={{ scale: 1.04 }}
          whileTap={{ scale: 0.96 }}
          transition={{ type: 'spring', stiffness: 500, damping: 28 }}
          className="flex h-8 cursor-pointer items-center gap-2 rounded-full border border-accent/60 bg-accent-soft px-3.5 text-[13px] font-semibold text-text shadow-[0_0_0_3px_color-mix(in_srgb,var(--accent)_18%,transparent)]"
        >
          <img src={markUrl} alt="" className="h-[14px]" draggable={false} />
          <span>Labs</span>
        </motion.button>
      </PopoverTrigger>
      <PopoverContent aria-label="STZ Labs" className="w-[400px] overflow-hidden p-0">
        <div className="border-b border-line-soft bg-gradient-to-b from-accent-soft to-surface px-4 pt-4 pb-3">
          <img src={logoUrl} alt="STZ Labs" className="h-12" draggable={false} />
          <div className="mt-2 text-xs text-muted">
            {t('about.byline', { name: info?.name ?? 'STZ GF Suite', version: info?.version ?? '', author: info?.author ?? '' })}
          </div>
          <div className="text-[13px] leading-snug text-text">{t('about.tagline')}</div>
          <div className="mt-3 flex gap-1.5">
            <Button variant="primary" size="sm" className="flex-1" onClick={() => info && go(info.site)}>
              <ExternalLink size={13} /> {t('about.visit')}
            </Button>
            <Button size="sm" onClick={() => info && go(info.github)}>
              GitHub
            </Button>
            <Button size="sm" onClick={() => info && go(info.discord)}>
              Discord
            </Button>
          </div>
        </div>
        <Helpers people={(info?.contributors ?? []).map((p) => (p.anonymous ? { ...p, name: t('about.anonymous') } : p))} />
      </PopoverContent>
    </Popover>
  )
}

function Avatar({ person, size = 32 }: { person: Contributor; size?: number }) {
  return (
    <span
      className="inline-flex flex-none items-center justify-center rounded-full border-2 border-surface font-semibold text-white"
      style={{ background: person.color, width: size, height: size, fontSize: Math.round(size * 0.42) }}
      title={person.name}
    >
      {person.anonymous ? '?' : person.name.slice(0, 1).toUpperCase()}
    </span>
  )
}

function Count({ value }: { value: number }) {
  const [shown, setShown] = useState(0)
  useEffect(() => {
    const frame = requestAnimationFrame(() => setShown(value))
    return () => cancelAnimationFrame(frame)
  }, [value])
  return <NumberFlow value={shown} />
}

type View = 'people' | 'versions'

function Helpers({ people }: { people: Contributor[] }) {
  const { t } = useTranslation()
  const [view, setView] = useState<View>('people')
  const total = people.reduce((sum, person) => sum + person.items.length, 0)
  return (
    <div className="px-4 pt-3 pb-4">
      <div className="mb-2 text-[11px] font-semibold uppercase tracking-wider text-muted">{t('about.helpers')}</div>
      <div className="mb-3 flex items-center gap-3">
        <div className="flex -space-x-2" aria-hidden="true">
          {people.map((person, index) => (
            <Avatar key={index} person={person} size={28} />
          ))}
        </div>
        <div className="min-w-0 flex-1 leading-tight">
          <div className="text-[13px] font-semibold">
            <Count value={people.length} /> {t('about.people', { count: people.length })}
          </div>
          <div className="text-xs text-muted">
            <Count value={total} /> {t('about.contributions', { count: total })}
          </div>
        </div>
      </div>
      <Tabs value={view} onValueChange={(value) => setView(value as View)} className="mb-3">
        <TabsList>
          <TabsTrigger value="people">{t('about.view.people')}</TabsTrigger>
          <TabsTrigger value="versions">{t('about.view.versions')}</TabsTrigger>
        </TabsList>
      </Tabs>
      <div className="max-h-[320px] overflow-auto pr-1">
        <AnimatePresence mode="wait" initial={false}>
          <motion.div
            key={view}
            initial={{ opacity: 0, x: view === 'people' ? -8 : 8 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, transition: { duration: 0.08 } }}
            transition={{ duration: 0.16 }}
          >
            {view === 'people' ? <PeopleView people={people} /> : <VersionsView people={people} />}
          </motion.div>
        </AnimatePresence>
      </div>
      <div className="mt-3 flex gap-2 text-xs leading-snug text-muted">
        <Lightbulb size={14} className="mt-0.5 flex-none text-warning" />
        {t('about.cta')}
      </div>
    </div>
  )
}

function PeopleView({ people }: { people: Contributor[] }) {
  const { t } = useTranslation()
  const [open, setOpen] = useState<number | null>(null)
  if (!people.length) return <div className="py-4 text-center text-xs text-muted">{t('about.empty')}</div>
  return (
    <LayoutGroup>
      <div className="flex flex-col gap-2">
        {people.map((person, index) => {
          const expanded = open === index
          return (
            <motion.div
              key={index}
              layout
              initial={{ opacity: 0, y: 6 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ layout: { type: 'spring', stiffness: 420, damping: 36 }, delay: 0.04 * index, duration: 0.2 }}
              className="rounded-xl border border-line bg-raised"
            >
              <motion.button
                layout="position"
                type="button"
                aria-expanded={expanded}
                onClick={() => setOpen(expanded ? null : index)}
                className="flex w-full cursor-pointer items-start gap-3 px-3 py-2.5 text-left"
              >
                <Avatar person={person} />
                <span className="min-w-0 flex-1">
                  <span className="flex items-baseline gap-1.5">
                    <span className="font-semibold">{person.name}</span>
                    <span className="text-xs text-muted">{t('about.contributionsCount', { count: person.items.length })}</span>
                    {person.since && (
                      <span className="ml-auto font-mono text-[10.5px] text-muted">{t('about.since', { version: person.since })}</span>
                    )}
                  </span>
                  <span className="mt-1 flex flex-wrap gap-1">
                    {person.tags.map((tag) => (
                      <Badge key={tag} tone={TAG_TONE[tag as keyof typeof TAG_TONE] ?? 'neutral'}>
                        {t(`about.tag.${tag}`)}
                      </Badge>
                    ))}
                  </span>
                  {!expanded && person.items[0] && (
                    <span className="mt-1 block truncate text-xs text-text-2">{person.items[0].text}</span>
                  )}
                </span>
                <motion.span animate={{ rotate: expanded ? 90 : 0 }} className="self-center text-muted">
                  <ChevronRight size={14} />
                </motion.span>
              </motion.button>
              <AnimatePresence initial={false}>
                {expanded && (
                  <motion.ul
                    initial={{ opacity: 0, height: 0 }}
                    animate={{ opacity: 1, height: 'auto' }}
                    exit={{ opacity: 0, height: 0 }}
                    className="m-0 flex list-none flex-col gap-1 overflow-hidden px-3 pb-3 pl-14 text-xs text-text-2"
                  >
                    {person.items.map((item, position) => (
                      <li key={position} className="flex gap-1.5">
                        <span className="text-accent-text">•</span>
                        <span className="min-w-0 flex-1">{item.text}</span>
                        {item.version && <span className="font-mono text-[10.5px] text-muted">{item.version}</span>}
                      </li>
                    ))}
                  </motion.ul>
                )}
              </AnimatePresence>
            </motion.div>
          )
        })}
      </div>
    </LayoutGroup>
  )
}

function VersionsView({ people }: { people: Contributor[] }) {
  const { t } = useTranslation()
  const groups = useMemo(() => {
    const map = new Map<string, { person: Contributor; text: string }[]>()
    for (const person of people)
      for (const item of person.items) {
        const key = item.version ?? ''
        if (!map.has(key)) map.set(key, [])
        map.get(key)!.push({ person, text: item.text })
      }
    return [...map.entries()].sort(([a], [b]) => (a === '' ? 1 : b === '' ? -1 : compareVersions(b, a)))
  }, [people])
  return (
    <ol className="m-0 flex list-none flex-col gap-3 border-l border-line pl-4">
      {groups.map(([version, entries]) => (
        <li key={version || 'earlier'} className="relative">
          <span className="absolute top-1.5 -left-[21px] size-2.5 rounded-full border-2 border-surface bg-accent" />
          <div className="font-mono text-xs font-semibold text-accent-text">{version || t('about.earlier')}</div>
          <ul className="m-0 mt-1 flex list-none flex-col gap-1.5 p-0 text-xs text-text-2">
            {entries.map(({ person, text }, position) => (
              <li key={position} className="flex gap-2">
                <Avatar person={person} size={18} />
                <span className="min-w-0 flex-1">
                  <span className="font-semibold text-text">{person.name}</span> — {text}
                </span>
              </li>
            ))}
          </ul>
        </li>
      ))}
    </ol>
  )
}
