// Engrenagem: idioma, tema, canal beta, atualizações e notas da versão.
import { RefreshCw, ScrollText, Settings } from 'lucide-react'
import { useState } from 'react'
import { useTranslation } from 'react-i18next'
import { Button } from '@/components/ui/button'
import { Hint, Popover, PopoverContent, PopoverTrigger } from '@/components/ui/overlay'
import { Separator, Switch, ToggleChip, ToggleGroup } from '@/components/ui/primitives'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { useApp } from '../core/appStore'
import type { Theme } from '../core/types'
import { LANGUAGES } from '../i18n'
import { THEMES, themeSwatch } from '../theme/theme'
import { useUpdates } from './updates'

export function SettingsMenu() {
  const { t } = useTranslation()
  const [open, setOpen] = useState(false)
  const info = useApp((s) => s.info)
  const update = useApp((s) => s.updateSettings)
  const checkNow = useUpdates((s) => s.check)
  const showNotes = useUpdates((s) => s.showReleaseNotes)
  if (!info) return null
  const settings = info.settings

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <Hint label={t('settings.title')}>
        <PopoverTrigger asChild>
          <Button variant="ghost" size="icon" aria-label={t('settings.title')}>
            <Settings size={18} />
          </Button>
        </PopoverTrigger>
      </Hint>
      <PopoverContent align="end" className="flex w-80 flex-col gap-4 p-4">
        <div className="text-sm font-semibold">{t('settings.title')}</div>

        <div className="flex flex-col gap-1.5">
          <span className="text-xs text-text-2">{t('settings.language')}</span>
          <Select value={settings.language} onValueChange={(language) => void update({ language })}>
            <SelectTrigger aria-label={t('settings.language')}>
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {LANGUAGES.map((language) => (
                <SelectItem key={language.code} value={language.code}>
                  {language.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div className="flex flex-col gap-1.5">
          <span className="text-xs text-text-2">{t('settings.theme')}</span>
          <ToggleGroup
            type="single"
            value={settings.theme}
            onValueChange={(theme) => theme && void update({ theme: theme as Theme })}
            className="flex flex-wrap gap-1.5"
            aria-label={t('settings.theme')}
          >
            {THEMES.map((theme) => (
              <ToggleChip key={theme} value={theme} dot={themeSwatch(theme)}>
                {t(`settings.themes.${theme}`)}
              </ToggleChip>
            ))}
          </ToggleGroup>
        </div>

        <SwitchRow
          label={t('settings.beta')}
          hint={t('settings.betaHint')}
          checked={settings.beta_channel}
          onChange={(value) => void update({ beta_channel: value })}
        />
        <SwitchRow
          label={t('settings.autoUpdate')}
          checked={settings.auto_update_check}
          onChange={(value) => void update({ auto_update_check: value })}
        />

        <Separator />
        <div className="flex flex-col gap-2">
          <Button size="sm" onClick={() => void checkNow(true)}>
            <RefreshCw size={14} /> {t('updates.checkNow')}
          </Button>
          <Button size="sm" variant="ghost" onClick={() => void showNotes()}>
            <ScrollText size={14} /> {t('updates.releaseNotes')}
          </Button>
        </div>
        <div className="text-center text-[11px] text-muted">
          {info.name} {info.version} · {t(`settings.channel.${info.channel}`)}
        </div>
      </PopoverContent>
    </Popover>
  )
}

function SwitchRow({ label, hint, checked, onChange }: { label: string; hint?: string; checked: boolean; onChange: (v: boolean) => void }) {
  return (
    <label className="flex cursor-pointer items-start justify-between gap-3">
      <span className="flex flex-col">
        <span className="text-sm">{label}</span>
        {hint && <span className="text-[11px] text-muted">{hint}</span>}
      </span>
      <Switch checked={checked} onCheckedChange={onChange} className="mt-0.5" />
    </label>
  )
}
