/** What a correction changed in a learner's sentence, word by word.
 * `fix`: a word that is new or different; `detail`: the same word with only its capital letters or punctuation
 * changed (a forgotten capital, a missing full stop), which the app underlines instead of calling a mistake. */
export type DiffKind = 'same' | 'detail' | 'fix'

/** A word without its capitals and punctuation ("Hund." → "hund"); a lone sign stays itself. */
const bare = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '') || w

/** True when two sentences have the same words and differ only in capitals, punctuation or spacing. */
export function onlyDetails(original: string, corrected: string): boolean {
  const words = (s: string) =>
    s
      .toLowerCase()
      .split(/\s+/)
      .map((w) => w.replace(/[^\p{L}\p{N}]/gu, ''))
      .filter(Boolean)
      .join(' ')
  return !!original.trim() && words(original) === words(corrected)
}

/** The corrected sentence as parts, each word marked against what the learner wrote (a word-level longest common
 * subsequence, comparing the bare words). Spaces are kept, so the parts join back into the sentence. */
export function markDiff(original: string, corrected: string): { text: string; kind: DiffKind }[] {
  const raw = original.trim().split(/\s+/).filter(Boolean)
  const a = raw.map(bare)
  const parts = corrected.split(/(\s+)/)
  const words = parts.filter((_, i) => i % 2 === 0)
  const b = words.map(bare)
  // lcs[i][j] = length of the LCS of a[i..] and b[j..]
  const lcs = Array.from({ length: a.length + 1 }, () => new Array<number>(b.length + 1).fill(0))
  for (let i = a.length - 1; i >= 0; i--)
    for (let j = b.length - 1; j >= 0; j--)
      lcs[i][j] = a[i] === b[j] ? lcs[i + 1][j + 1] + 1 : Math.max(lcs[i + 1][j], lcs[i][j + 1])
  const kind = new Map<number, DiffKind>()
  for (let i = 0, j = 0; i < a.length && j < b.length;) {
    if (a[i] === b[j]) {
      kind.set(j, raw[i] === words[j] ? 'same' : 'detail')
      i++
      j++
    } else if (lcs[i + 1][j] >= lcs[i][j + 1]) i++
    else j++
  }
  return parts
    .map((text, k) => {
      if (k % 2) return { text, kind: 'same' as DiffKind }
      const j = k / 2
      // An added sign alone (a dash, a question mark set apart) is a detail too
      const found = kind.get(j) ?? (/[\p{L}\p{N}]/u.test(text) ? 'fix' : 'detail')
      return { text, kind: found }
    })
    .filter((p) => p.text !== '')
}
