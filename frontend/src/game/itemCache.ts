// Detalhes e ícones dos itens, compartilhados por todas as ferramentas.
//
// Componentes pedem `useItem(id)` / `useIconSprite(id)`; os pedidos do mesmo instante são
// agrupados num único invoke (até 400 ids) e ficam em memória. Ícones vêm das folhas do
// pacote de dados: cada folha (1024 ícones) é baixada uma vez e recortada por CSS.
// Pacote novo instalado → `clearItemCache()`.
import { useSyncExternalStore } from 'react'
import { api } from '../core/api'
import type { IconPosition, ItemDetail } from '../core/types'

type Listener = () => void

const details = new Map<number, ItemDetail | null>()
const positions = new Map<number, IconPosition>()
const sheets = new Map<number, string | null>()
const listeners = new Set<Listener>()
let pendingDetails = new Set<number>()
let pendingIcons = new Set<number>()
let scheduled = false
let version = 0

const BATCH = 400

function notify() {
  version += 1
  listeners.forEach((listener) => listener())
}

function subscribe(listener: Listener) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}

const snapshot = () => version

async function flush() {
  scheduled = false
  const wantDetails = [...pendingDetails]
  const wantIcons = [...pendingIcons]
  pendingDetails = new Set()
  pendingIcons = new Set()
  const jobs: Promise<void>[] = []
  for (let i = 0; i < wantDetails.length; i += BATCH) {
    const chunk = wantDetails.slice(i, i + BATCH)
    jobs.push(
      api.game.items(chunk).then(
        (found) => chunk.forEach((id) => details.set(id, found[String(id)] ?? null)),
        () => chunk.forEach((id) => details.delete(id)),
      ),
    )
  }
  for (let i = 0; i < wantIcons.length; i += BATCH) {
    const chunk = wantIcons.slice(i, i + BATCH)
    jobs.push(
      api.game.icons(chunk).then(
        (found) => chunk.forEach((id) => positions.set(id, found[String(id)] ?? null)),
        () => chunk.forEach((id) => positions.delete(id)),
      ),
    )
  }
  await Promise.all(jobs)
  notify()
}

function schedule() {
  if (scheduled) return
  scheduled = true
  queueMicrotask(() => void flush())
}

function loadSheet(index: number) {
  if (sheets.has(index)) return
  sheets.set(index, null)
  void api.game.sheet(index).then(
    (url) => {
      sheets.set(index, url)
      notify()
    },
    () => sheets.delete(index),
  )
}

export function requestItems(ids: number[], withIcons = true): void {
  for (const id of ids) {
    if (!details.has(id)) {
      details.set(id, null)
      pendingDetails.add(id)
    }
    if (withIcons && !positions.has(id)) {
      positions.set(id, null)
      pendingIcons.add(id)
    }
  }
  if (pendingDetails.size || pendingIcons.size) schedule()
}

export function getItem(id: number): ItemDetail | null {
  return details.get(id) ?? null
}

export function useItem(id: number | null | undefined): ItemDetail | null {
  useSyncExternalStore(subscribe, snapshot)
  if (id == null) return null
  if (!details.has(id)) requestItems([id])
  return details.get(id) ?? null
}

export interface IconSprite {
  sheet: string
  x: number
  y: number
}

/** Folha + posição do ícone do item (null enquanto carrega ou se não houver ícone). */
export function useIconSprite(id: number | null | undefined): IconSprite | null {
  useSyncExternalStore(subscribe, snapshot)
  if (id == null) return null
  if (!positions.has(id)) requestItems([id])
  const position = positions.get(id)
  if (!position) return null
  const [sheet, x, y] = position
  if (!sheets.has(sheet)) loadSheet(sheet)
  const url = sheets.get(sheet)
  return url ? { sheet: url, x, y } : null
}

export function clearItemCache(): void {
  details.clear()
  positions.clear()
  sheets.clear()
  notify()
}
