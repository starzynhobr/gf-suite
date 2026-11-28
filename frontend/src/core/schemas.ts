// Contratos com o Python (zod). Toda resposta da ponte passa por aqui: se o backend mudar
// o formato, o erro aparece na hora e no lugar certo, não como `undefined` no meio da tela.
// Os tipos do front saem destes schemas (z.infer), então não há duas definições para manter.
import { z } from 'zod'

export const ThemeSchema = z.enum(['dark', 'light', 'violet', 'pink', 'crimson'])

export const AppSettingsSchema = z.object({
  language: z.string(),
  theme: ThemeSchema.catch('dark'),
  beta_channel: z.boolean(),
  auto_update_check: z.boolean(),
})

export const AppInfoSchema = z.object({
  name: z.string(),
  author: z.string(),
  version: z.string(),
  channel: z.enum(['beta', 'stable']),
  dev: z.boolean(),
  installed: z.boolean(),
  links: z.object({ site: z.string(), github: z.string(), discord: z.string() }),
  settings: AppSettingsSchema,
  languages: z.array(z.string()),
  themes: z.array(ThemeSchema.or(z.string())),
})

export const ContributorSchema = z.object({
  name: z.string(),
  anonymous: z.boolean().default(false),
  color: z.string(),
  tags: z.array(z.string()),
  items: z.array(z.object({ text: z.string(), version: z.string().nullable(), tool: z.string().nullable() })),
  since: z.string().nullable(),
})

export const AboutInfoSchema = z.object({
  name: z.string(),
  version: z.string(),
  author: z.string(),
  site: z.string(),
  github: z.string(),
  discord: z.string(),
  contributors: z.array(ContributorSchema),
})

export const NoticeSchema = z.object({
  id: z.string(),
  level: z.enum(['info', 'warning']).catch('info'),
  text: z.string(),
  url: z.string().nullable(),
})

export const StartupNoticesSchema = z.object({
  loaded: z.boolean(),
  needs_update: z.boolean(),
  min_version: z.string().nullable(),
  disabled: z.array(z.string()),
  messages: z.array(NoticeSchema),
})

const Entry = z.tuple([z.string(), z.string()])
export const NotesPayloadSchema = z.object({
  grouped: z.boolean(),
  releases: z.array(
    z.object({
      version: z.string(),
      date: z.string(),
      sections: z.object({ new: z.array(Entry), improved: z.array(Entry), fixed: z.array(Entry) }),
    }),
  ),
})

export const UpdateCheckSchema = z.discriminatedUnion('status', [
  z.object({ status: z.literal('not_due') }),
  z.object({ status: z.literal('skipped'), version: z.string() }),
  z.object({ status: z.literal('latest'), beta: z.boolean(), current: z.string() }),
  z.object({ status: z.literal('error'), error: z.string(), beta: z.boolean() }),
  NotesPayloadSchema.extend({
    status: z.literal('offer'),
    beta: z.boolean(),
    version: z.string(),
    current: z.string(),
    page_url: z.string(),
    fallback_text: z.string(),
    verified: z.boolean(),
    can_install: z.boolean(),
  }),
])

export const DataStatusSchema = z.object({
  ready: z.boolean(),
  version: z.string().nullable(),
  source: z.string().optional(),
  languages: z.array(z.string()).optional(),
  items: z.number().optional(),
  recipes: z.number().optional(),
  craftable: z.number().optional(),
  icons: z.number().optional(),
  sheets: z.number().optional(),
})

export const StatKey = z.enum(['pdef', 'mdef', 'str', 'vit', 'int', 'wil', 'agi'])

export const ItemDetailSchema = z.object({
  id: z.number(),
  name: z.string(),
  desc: z.string(),
  q: z.number(),
  lvl: z.number(),
  type: z.number(),
  classes: z.array(z.string()),
  stats: z.partialRecord(StatKey, z.number()),
  dur: z.number(),
  recipes: z.number(),
  used_in: z.number(),
})

/** [folha, coluna, linha] do ícone nas folhas do pacote de dados. */
export const IconPositionSchema = z.tuple([z.number(), z.number(), z.number()]).nullable()

export const GameMetaSchema = z.object({
  lineages: z.array(z.object({ id: z.number(), name: z.string(), path: z.array(z.string()) })),
  types: z.array(z.object({ id: z.number(), count: z.number() })),
  qualities: z.array(z.object({ id: z.number(), count: z.number() })),
  level_range: z.tuple([z.number(), z.number()]),
})

export type Theme = z.infer<typeof ThemeSchema>
export type AppSettings = z.infer<typeof AppSettingsSchema>
export type AppInfo = z.infer<typeof AppInfoSchema>
export type Contributor = z.infer<typeof ContributorSchema>
export type AboutInfo = z.infer<typeof AboutInfoSchema>
export type Notice = z.infer<typeof NoticeSchema>
export type StartupNotices = z.infer<typeof StartupNoticesSchema>
export type NotesPayload = z.infer<typeof NotesPayloadSchema>
export type UpdateCheck = z.infer<typeof UpdateCheckSchema>
export type DataStatus = z.infer<typeof DataStatusSchema>
export type ItemDetail = z.infer<typeof ItemDetailSchema>
export type IconPosition = z.infer<typeof IconPositionSchema>
export type GameMeta = z.infer<typeof GameMetaSchema>
