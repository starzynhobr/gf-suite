import { act, fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'

vi.mock('../game/itemCache', () => ({
  useItem: () => ({ id: 1, name: 'Elmo Teste', desc: 'Desc', q: 7, lvl: 90, type: 1, classes: ['Ronin'], stats: { pdef: 10 }, dur: 0, recipes: 1, used_in: 0 }),
  useIconSprite: () => null,
  getItem: () => null,
}))

import { TooltipProvider } from '@/components/ui/overlay'
import '../i18n'
import { ItemTile } from './ItemTile'

describe('ItemTile', () => {
  it('mostra o tooltip do item ao passar o mouse', async () => {
    vi.useFakeTimers()
    render(
      <TooltipProvider delayDuration={100}>
        <ItemTile item={1} />
      </TooltipProvider>,
    )
    const button = screen.getByRole('button')
    fireEvent.pointerMove(button, { pointerType: 'mouse' })
    await act(async () => {
      vi.advanceTimersByTime(300)
    })
    expect(screen.getAllByText('Elmo Teste').length).toBeGreaterThan(0)
    expect(screen.getAllByText('Ronin').length).toBeGreaterThan(0)
    vi.useRealTimers()
  })
})
