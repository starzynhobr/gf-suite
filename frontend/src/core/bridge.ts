// Ponte com o Python (pywebview js_api). Contrato em backend/gf_suite/bridge.py.
//
// Front -> Python: `invoke('namespace', 'método', ...args)`; erros viram BridgeError.
// Python -> front: `on('evento', fn)`; o Python chama window.__gfs.emit(evento, dados).

type Handler = (payload: unknown) => void

interface InvokeResult {
  ok: boolean
  data?: unknown
  error?: { code: string; message: string }
}

declare global {
  interface Window {
    pywebview?: { api: { invoke: (ns: string, method: string, args: unknown[]) => Promise<InvokeResult> } }
    __gfs: { emit: (event: string, payload: unknown) => void }
  }
}

export class BridgeError extends Error {
  readonly code: string
  constructor(code: string, message: string) {
    super(message || code)
    this.code = code
  }
}

const handlers = new Map<string, Set<Handler>>()

window.__gfs = {
  emit(event, payload) {
    handlers.get(event)?.forEach((handler) => handler(payload))
  },
}

export function on(event: string, handler: Handler): () => void {
  if (!handlers.has(event)) handlers.set(event, new Set())
  handlers.get(event)!.add(handler)
  return () => {
    handlers.get(event)?.delete(handler)
  }
}

/** Fora do app (navegador comum) não há ponte: a interface mostra um aviso. */
export const hasBridge = (): boolean => Boolean(window.pywebview?.api) || 'pywebview' in window

const ready: Promise<void> = new Promise((resolve) => {
  if (window.pywebview?.api) resolve()
  else window.addEventListener('pywebviewready', () => resolve(), { once: true })
})

export async function invoke<T = unknown>(namespace: string, method: string, ...args: unknown[]): Promise<T> {
  await ready
  const api = window.pywebview?.api
  if (!api) throw new BridgeError('no_bridge', 'pywebview indisponível')
  const result = await api.invoke(namespace, method, args)
  if (!result?.ok) throw new BridgeError(result?.error?.code ?? 'unknown', result?.error?.message ?? '')
  return result.data as T
}

/** Espera a ponte por até `ms`; false = rodando num navegador comum. */
export function waitForBridge(ms = 2500): Promise<boolean> {
  return Promise.race([ready.then(() => true), new Promise<boolean>((r) => setTimeout(() => r(false), ms))])
}
