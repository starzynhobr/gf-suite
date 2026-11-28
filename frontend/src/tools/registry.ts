// Ferramentas da suíte, na ordem da barra. Para acrescentar uma:
//   1. backend: backend/gf_suite/tools/<id>/ + TOOL_MODULES em tools/__init__.py
//   2. front: src/tools/<id>/index.tsx (página) e uma entrada aqui
//   3. textos: common.json → tools.<id> e, se precisar, locales/*/<id>.json
import { Hammer } from 'lucide-react'
import type { ToolDefinition } from './types'

export const TOOLS: ToolDefinition[] = [{ id: 'craft', path: '/craft', icon: Hammer, needsData: true, load: () => import('./craft') }]

export const DEFAULT_TOOL = TOOLS[0]
