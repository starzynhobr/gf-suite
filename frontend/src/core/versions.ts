/** Ordem de versões igual à do atualizador: 0.1.0-beta.1 < 0.1.0-beta.2 < 0.1.0-rc.1 < 0.1.0. */
export function compareVersions(a: string, b: string): number {
  const stages: Record<string, number> = { alpha: 0, beta: 1, rc: 2 }
  const parse = (text: string) => {
    const match = /^(\d+(?:\.\d+){0,3})(?:-(alpha|beta|rc)\.?(\d*))?/i.exec(text.trim()) ?? ['', '0']
    const parts = match[1].split('.').map(Number)
    while (parts.length < 4) parts.push(0)
    const stage = match[2] ? stages[match[2].toLowerCase()] : 3
    return [...parts, stage, Number(match[3] || 0)]
  }
  const left = parse(a)
  const right = parse(b)
  for (let i = 0; i < left.length; i += 1) {
    if (left[i] !== right[i]) return left[i] - right[i]
  }
  return 0
}
