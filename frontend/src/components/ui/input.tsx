// shadcn/ui Input + NumberField (campo numérico com botões − / + próprios, sem as setas do navegador).
import { Minus, Plus } from 'lucide-react'
import type { ComponentProps } from 'react'
import { cn } from '@/lib/utils'

export function Input({ className, type = 'text', ...props }: ComponentProps<'input'>) {
  return (
    <input
      type={type}
      data-slot="input"
      className={cn(
        'h-9 w-full min-w-0 rounded-lg border border-line bg-bg px-3 text-sm text-text outline-none transition placeholder:text-muted',
        'hover:border-accent/60 focus-visible:border-accent focus-visible:ring-2 focus-visible:ring-accent/30',
        className,
      )}
      {...props}
    />
  )
}

interface NumberFieldProps {
  value: number | null
  onChange: (value: number | null) => void
  min?: number
  max?: number
  step?: number
  placeholder?: string
  label: string
  decrementLabel: string
  incrementLabel: string
  size?: 'sm' | 'md'
  className?: string
}

/** Número com − / +: setas do teclado também funcionam; vazio = null. */
export function NumberField({
  value,
  onChange,
  min = 0,
  max = 9_999_999,
  step = 1,
  placeholder,
  label,
  decrementLabel,
  incrementLabel,
  size = 'md',
  className,
}: NumberFieldProps) {
  const clamp = (n: number) => Math.max(min, Math.min(max, n))
  const bump = (delta: number) => onChange(clamp((value ?? 0) + delta))
  const h = size === 'sm' ? 'h-7' : 'h-9'
  const buttonClass = cn(
    'flex w-6 flex-none cursor-pointer items-center justify-center text-muted transition hover:bg-raised hover:text-text disabled:pointer-events-none disabled:opacity-40',
  )
  return (
    <div
      className={cn(
        'flex items-stretch overflow-hidden rounded-lg border border-line bg-bg transition focus-within:border-accent focus-within:ring-2 focus-within:ring-accent/30 hover:border-accent/60',
        h,
        className,
      )}
    >
      <button type="button" tabIndex={-1} aria-label={decrementLabel} className={buttonClass} disabled={(value ?? 0) <= min} onClick={() => bump(-step)}>
        <Minus size={11} />
      </button>
      <input
        type="text"
        inputMode="numeric"
        aria-label={label}
        value={value ?? ''}
        placeholder={placeholder}
        onChange={(event) => {
          const digits = event.target.value.replace(/\D+/g, '')
          onChange(digits === '' ? null : clamp(Number(digits)))
        }}
        onKeyDown={(event) => {
          if (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') return
          event.preventDefault()
          const delta = event.shiftKey ? step * 10 : step
          bump(event.key === 'ArrowUp' ? delta : -delta)
        }}
        className={cn('tabular w-full min-w-0 bg-transparent text-center text-text outline-none placeholder:text-muted', size === 'sm' ? 'text-xs' : 'text-sm')}
      />
      <button type="button" tabIndex={-1} aria-label={incrementLabel} className={buttonClass} disabled={(value ?? 0) >= max} onClick={() => bump(step)}>
        <Plus size={11} />
      </button>
    </div>
  )
}
