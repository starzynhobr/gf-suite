// Chamadas da suíte (núcleo), com a resposta validada por zod. Cada ferramenta tem o seu
// api.ts em tools/<id>/ seguindo o mesmo padrão (call(schema, …)).
import { z } from 'zod'
import { invoke } from './bridge'
import {
  AboutInfoSchema,
  AppInfoSchema,
  AppSettingsSchema,
  DataStatusSchema,
  GameMetaSchema,
  IconPositionSchema,
  ItemDetailSchema,
  NotesPayloadSchema,
  StartupNoticesSchema,
  UpdateCheckSchema,
  type AppSettings,
} from './schemas'

/** invoke + validação: o formato errado vira erro claro com o nome do método. */
export async function call<S extends z.ZodType>(schema: S, namespace: string, method: string, ...args: unknown[]): Promise<z.infer<S>> {
  const data = await invoke(namespace, method, ...args)
  const parsed = schema.safeParse(data)
  if (!parsed.success) {
    console.error(`${namespace}.${method}: resposta fora do contrato`, z.prettifyError(parsed.error), data)
    throw new Error(`${namespace}.${method}: resposta fora do contrato`)
  }
  return parsed.data
}

const Void = z.unknown()

export const api = {
  app: {
    info: () => call(AppInfoSchema, 'app', 'info'),
    setSettings: (patch: Partial<AppSettings>) => call(AppSettingsSchema, 'app', 'set_settings', patch),
    openUrl: (url: string) => call(z.boolean(), 'app', 'open_url', url),
    whatsNew: () => call(NotesPayloadSchema.nullable(), 'app', 'whats_new'),
    releaseNotes: () => call(NotesPayloadSchema, 'app', 'release_notes'),
  },
  about: {
    info: () => call(AboutInfoSchema, 'about', 'info'),
  },
  notices: {
    startup: () => call(StartupNoticesSchema, 'notices', 'startup'),
    seen: (id: string) => call(Void, 'notices', 'seen', id),
  },
  updates: {
    check: (manual: boolean) => call(UpdateCheckSchema, 'updates', 'check', manual),
    install: (version: string) => call(z.boolean(), 'updates', 'install', version),
    skip: (version: string) => call(Void, 'updates', 'skip', version),
  },
  game: {
    status: () => call(DataStatusSchema, 'game', 'status'),
    meta: () => call(GameMetaSchema, 'game', 'meta'),
    items: (ids: number[]) => call(z.record(z.string(), ItemDetailSchema), 'game', 'items', ids),
    icons: (ids: number[]) => call(z.record(z.string(), IconPositionSchema), 'game', 'icons', ids),
    sheet: (index: number) => call(z.string().nullable(), 'game', 'sheet', index),
  },
}
