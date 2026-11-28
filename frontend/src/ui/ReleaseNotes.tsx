import { useTranslation } from 'react-i18next'
import type { NotesPayload } from '../core/types'

const SECTIONS = ['new', 'improved', 'fixed'] as const
const DOT = { new: 'bg-success', improved: 'bg-info', fixed: 'bg-warning' }

export function ReleaseNotes({ notes }: { notes: NotesPayload }) {
  const { t } = useTranslation()
  return (
    <div className="flex flex-col gap-5">
      {notes.releases.map((release) => (
        <section key={release.version} className="flex flex-col gap-3">
          {notes.grouped && (
            <div className="text-xs font-semibold uppercase tracking-wide text-muted">
              {release.version} {release.date && `· ${release.date}`}
            </div>
          )}
          {SECTIONS.filter((name) => release.sections[name]?.length).map((name) => (
            <div key={name} className="flex flex-col gap-2">
              <div className="flex items-center gap-2 text-xs font-semibold text-text-2">
                <span className={`size-2 rounded-full ${DOT[name]}`} />
                {t(`notes.${name}`)}
              </div>
              <ul className="m-0 flex list-none flex-col gap-2 p-0">
                {release.sections[name].map(([title, body]) => (
                  <li key={title} className="rounded-lg bg-raised px-3 py-2">
                    <div className="text-sm font-medium">{title}</div>
                    {body && <div className="text-xs text-text-2">{body}</div>}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </section>
      ))}
    </div>
  )
}
