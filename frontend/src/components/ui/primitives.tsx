// shadcn/ui: Switch, Tabs, Checkbox, ToggleGroup, Badge, Separator, ScrollArea (Radix), nos tokens da suíte.
import { cva, type VariantProps } from 'class-variance-authority'
import { Check } from 'lucide-react'
import {
  Checkbox as CheckboxPrimitive,
  ScrollArea as ScrollAreaPrimitive,
  Separator as SeparatorPrimitive,
  Switch as SwitchPrimitive,
  Tabs as TabsPrimitive,
  ToggleGroup as ToggleGroupPrimitive,
} from 'radix-ui'
import type { ComponentProps } from 'react'
import { cn } from '@/lib/utils'

export function Switch({ className, ...props }: ComponentProps<typeof SwitchPrimitive.Root>) {
  return (
    <SwitchPrimitive.Root
      data-slot="switch"
      className={cn(
        'peer inline-flex h-5 w-9 flex-none cursor-pointer items-center rounded-full border border-transparent transition outline-none',
        'focus-visible:ring-2 focus-visible:ring-accent/40 data-[state=checked]:bg-accent data-[state=unchecked]:bg-raised-hover disabled:cursor-not-allowed disabled:opacity-50',
        className,
      )}
      {...props}
    >
      <SwitchPrimitive.Thumb className="pointer-events-none block size-4 rounded-full bg-on-accent shadow transition-transform data-[state=checked]:translate-x-[17px] data-[state=unchecked]:translate-x-0.5" />
    </SwitchPrimitive.Root>
  )
}

export const Tabs = TabsPrimitive.Root

export function TabsList({ className, ...props }: ComponentProps<typeof TabsPrimitive.List>) {
  return <TabsPrimitive.List className={cn('grid auto-cols-fr grid-flow-col gap-1 rounded-xl border border-line bg-bg p-1', className)} {...props} />
}

export function TabsTrigger({ className, ...props }: ComponentProps<typeof TabsPrimitive.Trigger>) {
  return (
    <TabsPrimitive.Trigger
      className={cn(
        'h-8 cursor-pointer rounded-lg text-xs text-muted transition outline-none hover:text-text',
        'focus-visible:ring-2 focus-visible:ring-accent/40 data-[state=active]:border data-[state=active]:border-accent/60 data-[state=active]:bg-selected data-[state=active]:text-text',
        className,
      )}
      {...props}
    />
  )
}

export const TabsContent = TabsPrimitive.Content

export function Checkbox({ className, ...props }: ComponentProps<typeof CheckboxPrimitive.Root>) {
  return (
    <CheckboxPrimitive.Root
      data-slot="checkbox"
      className={cn(
        'peer flex size-4 flex-none cursor-pointer items-center justify-center rounded border border-line bg-bg transition outline-none',
        'focus-visible:ring-2 focus-visible:ring-accent/40 data-[state=checked]:border-accent data-[state=checked]:bg-accent data-[state=checked]:text-on-accent',
        className,
      )}
      {...props}
    >
      <CheckboxPrimitive.Indicator>
        <Check size={11} strokeWidth={3} />
      </CheckboxPrimitive.Indicator>
    </CheckboxPrimitive.Root>
  )
}

export const ToggleGroup = ToggleGroupPrimitive.Root

/** Botão de filtro em forma de pílula (qualidade, parte…). */
export function ToggleChip({ className, dot, children, ...props }: ComponentProps<typeof ToggleGroupPrimitive.Item> & { dot?: string }) {
  return (
    <ToggleGroupPrimitive.Item
      className={cn(
        'inline-flex min-h-8 cursor-pointer items-center gap-1.5 rounded-full border border-line bg-raised px-3 text-xs text-text-2 transition outline-none',
        'hover:text-text focus-visible:ring-2 focus-visible:ring-accent/40 data-[state=on]:border-accent data-[state=on]:bg-selected data-[state=on]:text-text',
        className,
      )}
      {...props}
    >
      {dot && <span className="size-2 rounded-full" style={{ background: dot }} />}
      {children}
    </ToggleGroupPrimitive.Item>
  )
}

const badgeVariants = cva('inline-flex items-center rounded-md border px-1.5 text-[11px] leading-5 font-medium', {
  variants: {
    tone: {
      neutral: 'border-line bg-raised text-text-2',
      accent: 'border-accent/40 bg-accent/10 text-accent-text',
      info: 'border-info/40 bg-info/10 text-info',
      success: 'border-success/40 bg-success/10 text-success',
      warning: 'border-warning/40 bg-warning/10 text-warning',
    },
  },
  defaultVariants: { tone: 'neutral' },
})

export function Badge({ className, tone, ...props }: ComponentProps<'span'> & VariantProps<typeof badgeVariants>) {
  return <span className={cn(badgeVariants({ tone }), className)} {...props} />
}

export function Separator({ className, ...props }: ComponentProps<typeof SeparatorPrimitive.Root>) {
  return <SeparatorPrimitive.Root className={cn('shrink-0 bg-line-soft data-[orientation=horizontal]:h-px data-[orientation=horizontal]:w-full data-[orientation=vertical]:w-px', className)} {...props} />
}

export function ScrollArea({ className, children, ...props }: ComponentProps<typeof ScrollAreaPrimitive.Root>) {
  return (
    <ScrollAreaPrimitive.Root className={cn('relative overflow-hidden', className)} {...props}>
      <ScrollAreaPrimitive.Viewport className="size-full rounded-[inherit]">{children}</ScrollAreaPrimitive.Viewport>
      <ScrollAreaPrimitive.Scrollbar orientation="vertical" className="flex w-2 touch-none p-px select-none">
        <ScrollAreaPrimitive.Thumb className="relative flex-1 rounded-full bg-line hover:bg-muted" />
      </ScrollAreaPrimitive.Scrollbar>
    </ScrollAreaPrimitive.Root>
  )
}
