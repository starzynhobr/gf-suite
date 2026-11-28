import { describe, expect, it } from 'vitest'
import { compareVersions } from './versions'

describe('compareVersions', () => {
  it('ordena betas antes da estável, como o atualizador', () => {
    const order = ['0.1.0-beta.1', '0.1.0-beta.2', '0.1.0-rc.1', '0.1.0', '0.1.1']
    expect([...order].reverse().sort(compareVersions)).toEqual(order)
  })
})
