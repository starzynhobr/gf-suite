import { describe, expect, it } from 'vitest'
import { RESOURCES } from '.'
import { SLOT_GROUPS } from '../tools/craft/Catalog'

describe('traduções', () => {
  it('toda parte do catálogo tem rótulo em todos os idiomas', () => {
    for (const [language, namespaces] of Object.entries(RESOURCES)) {
      for (const group of SLOT_GROUPS) {
        expect((namespaces.craft.slot as Record<string, string>)[group.key], `${language} slot.${group.key}`).toBeTruthy()
      }
    }
  })

  it('qualidades 0..7 existem em todos os idiomas', () => {
    for (const namespaces of Object.values(RESOURCES)) {
      for (let q = 0; q <= 7; q += 1) expect((namespaces.common.quality as Record<string, string>)[q]).toBeTruthy()
    }
  })
})
