/** How a Russian word reads in Latin letters (a simple, readable scheme close to BGN/PCGN: щ → shch, ы → y,
 * ь and ъ left out), so a beginner can say a word before knowing every Cyrillic letter. Stress is not shown. */
const MAP: Record<string, string> = {
  а: 'a', б: 'b', в: 'v', г: 'g', д: 'd', е: 'e', ё: 'yo', ж: 'zh', з: 'z', и: 'i', й: 'y', к: 'k', л: 'l',
  м: 'm', н: 'n', о: 'o', п: 'p', р: 'r', с: 's', т: 't', у: 'u', ф: 'f', х: 'kh', ц: 'ts', ч: 'ch', ш: 'sh',
  щ: 'shch', ъ: '', ы: 'y', ь: '', э: 'e', ю: 'yu', я: 'ya',
} // prettier-ignore

export const hasCyrillic = (s: string) => /[\u0400-\u04FF]/.test(s)

export function translit(s: string): string {
  let out = ''
  for (const ch of s) {
    const low = ch.toLowerCase()
    const m = MAP[low]
    if (m === undefined) out += ch
    else out += ch === low || !m ? m : m[0].toUpperCase() + m.slice(1)
  }
  return out
}
