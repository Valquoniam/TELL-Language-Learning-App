/** Which words of a corrected sentence differ from what the learner wrote: a word-level longest common subsequence.
 * Returns the corrected sentence as parts, `changed` for the words that are new or different. Spaces are kept. */
export function wordDiff(original: string, corrected: string): { text: string; changed: boolean }[] {
  const a = original.trim().split(/\s+/).filter(Boolean)
  const parts = corrected.split(/(\s+)/)
  const b = parts.filter((_, i) => i % 2 === 0)
  // lcs[i][j] = length of the LCS of a[i..] and b[j..]
  const lcs = Array.from({ length: a.length + 1 }, () => new Array<number>(b.length + 1).fill(0))
  for (let i = a.length - 1; i >= 0; i--)
    for (let j = b.length - 1; j >= 0; j--)
      lcs[i][j] = a[i] === b[j] ? lcs[i + 1][j + 1] + 1 : Math.max(lcs[i + 1][j], lcs[i][j + 1])
  const kept = new Set<number>()
  for (let i = 0, j = 0; i < a.length && j < b.length;) {
    if (a[i] === b[j]) {
      kept.add(j)
      i++
      j++
    } else if (lcs[i + 1][j] >= lcs[i][j + 1]) i++
    else j++
  }
  return parts
    .map((text, k) => ({ text, changed: k % 2 === 0 && text !== '' && !kept.has(k / 2) }))
    .filter((p) => p.text !== '')
}
