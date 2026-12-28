/** How a sentence splits into the pieces that can be tapped: words, except that a definite article goes with its
 * noun, whose card it opens. Alone, "Das" means nothing to look up. Right before the noun the two are one piece
 * ("Das Geschäft", "l’homme"); with adjectives between, each word stays its own piece and the article still opens
 * the noun ("das neue Buch": das → Buch, neue → neue). Possessives, demonstratives and the rest are words. */
import { cleanWord } from './lang'

/** The definite articles, by language. Swedish puts its article on the end of the noun (huset). */
const ARTICLES: Record<string, string> = {
  de: `der die das den dem des`,
  fr: `le la les`,
  es: `el la los las`,
  it: `il lo la i gli le`,
  pt: `o a os as`,
  nl: `de het`,
}
/** After these (a subject, a negation, a pronoun), le/la/les… are object pronouns, not articles: je le vois. */
const BEFORE_PRONOUN: Record<string, string> = {
  fr: `je tu il elle on nous vous ils elles ne n’ n' me te se`,
  es: `yo tú él ella usted nosotros nosotras vosotros ellos ellas ustedes no me te se nos os`,
  it: `io tu lui lei noi voi loro non mi ti si ci vi`,
  pt: `eu tu ele ela você nós eles elas vocês não me te se`,
}
/** Italian and Portuguese put the article before a possessive too: il mio amico, o meu amigo. */
const POSSESSIVES: Record<string, string> = {
  it: `mio mia miei mie tuo tua tuoi tue suo sua suoi sue nostro nostra nostri nostre vostro vostra vostri vostre`,
  pt: `meu minha meus minhas teu tua teus tuas seu sua seus suas nosso nossa nossos nossas`,
}
const sets = (m: Record<string, string>) =>
  Object.fromEntries(Object.entries(m).map(([l, s]) => [l, new Set(s.split(/\s+/))]))
const SETS = sets(ARTICLES)
const AFTER = sets(BEFORE_PRONOUN)
const POSS = sets(POSSESSIVES)

/** German adjectives before a noun always carry an ending: das neue Buch, dem alten Freund. */
const DE_ADJ = /(e|en|er|es|em)$/

/** French and Italian elide a small word onto the next: l’homme, j’aime, dell’anno → homme, aime, anno. */
const ELIDED = /^(?:l|d|j|m|t|s|n|c|qu|un|dell|all|dall|nell|sull)['’](\p{L}.*)$/iu

export interface TapPiece {
  text: string // as written, spaces and punctuation included
  pick?: string // the word to look up; none: not tappable (a space)
}

export function tapPieces(text: string, lang: string): TapPiece[] {
  const toks = text.split(/(\s+)/)
  const arts = SETS[lang]
  const out: TapPiece[] = []
  const word = (t: string | undefined) => (t ? cleanWord(t) : '')
  const endsPhrase = (t: string) => word(t) !== t.replace(/^[^\p{L}]+/u, '') // punctuation after the word
  const pickOf = (w: string) => (['fr', 'it'].includes(lang) ? (w.match(ELIDED)?.[1] ?? w) : w)
  for (let i = 0; i < toks.length; i++) {
    const tok = toks[i]
    const w = word(tok)
    if (!w) {
      out.push({ text: tok })
      continue
    }
    // The noun this article goes with: the next word, or in German the next capitalised one, past adjectives
    let noun = -1
    const prev = word(toks[i - 2]).toLowerCase()
    if (arts?.has(w.toLowerCase()) && !endsPhrase(tok) && !AFTER[lang]?.has(prev)) {
      for (let j = i + 2, n = 0; j < toks.length && n < 3; j += 2, n++) {
        const next = word(toks[j])
        if (!next || arts.has(next.toLowerCase())) break
        if (POSS[lang]?.has(next.toLowerCase()) && !endsPhrase(toks[j])) continue
        if (lang !== 'de' || /^\p{Lu}/u.test(next)) {
          noun = j
          break
        }
        if (!DE_ADJ.test(next) || endsPhrase(toks[j])) break
      }
    }
    if (noun < 0) out.push({ text: tok, pick: pickOf(w) })
    else if (noun === i + 2) {
      out.push({ text: toks.slice(i, noun + 1).join(''), pick: pickOf(word(toks[noun])) })
      i = noun
    } else out.push({ text: tok, pick: pickOf(word(toks[noun])) })
  }
  return out
}
