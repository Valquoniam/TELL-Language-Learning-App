/** How a sentence splits into the pieces that can be tapped: words, except that an article or another determiner
 * goes with its noun ("Das Geschäft", "das neue Buch", "im Haus", "l’homme"), which opens the noun's card. Alone,
 * "Das" means nothing to look up. */
import { cleanWord } from './lang'

/** Articles, possessives, demonstratives and preposition + article contractions, by language. */
const DETERMINERS: Record<string, string> = {
  de: `der die das den dem des ein eine einen einem einer eines kein keine keinen keinem keiner keines mein meine
    meinen meinem meiner meines dein deine deinen deinem deiner deines sein seine seinen seinem seiner seines ihr ihre
    ihren ihrem ihrer ihres unser unsere unseren unserem unserer unseres euer eure euren eurem eurer eures dieser diese
    dieses diesen diesem jeder jede jedes jeden jedem welcher welche welches welchen welchem im am zum zur beim vom
    ins ans aufs`,
  fr: `le la les un une des du au aux mon ma mes ton ta tes son sa ses notre nos votre vos leur leurs ce cet cette ces`,
  es: `el la los las un una unos unas del al mi mis tu tus su sus nuestro nuestra nuestros nuestras vuestro vuestra
    vuestros vuestras este esta estos estas ese esa esos esas aquel aquella aquellos aquellas`,
  it: `il lo la i gli le un uno una del dello della dei degli delle al allo alla ai agli alle nel nello nella nei
    negli nelle sul sullo sulla sui sugli sulle dal dallo dalla dai dagli dalle mio mia miei mie tuo tua tuoi tue suo
    sua suoi sue nostro nostra nostri nostre vostro vostra vostri vostre questo questa questi queste quel quello quella
    quei quegli quelle`,
  pt: `o a os as um uma uns umas do da dos das no na nos nas ao à aos às meu minha meus minhas teu tua teus tuas seu
    sua seus suas este esta estes estas esse essa esses essas aquele aquela aqueles aquelas`,
  // not the words that are as often pronouns or verbs: nl je, zijn, haar, dat, die; sv den, det, de, er
  nl: `de het een mijn jouw ons onze deze dit elk elke`,
  sv: `en ett min mitt mina din ditt dina hans hennes vår vårt våra ert era deras denna detta dessa`,
}
/** After these (a subject, a negation, a pronoun), le/la/les… are object pronouns, not articles: je le vois. */
const BEFORE_PRONOUN: Record<string, string> = {
  fr: `je tu il elle on nous vous ils elles ne n’ n' me te se`,
  es: `yo tú él ella usted nosotros nosotras vosotros ellos ellas ustedes no me te se nos os`,
  it: `io tu lui lei noi voi loro non mi ti si ci vi`,
  pt: `eu tu ele ela você nós eles elas vocês não me te se`,
}
const AFTER = Object.fromEntries(Object.entries(BEFORE_PRONOUN).map(([l, s]) => [l, new Set(s.split(/\s+/))]))
const SETS = Object.fromEntries(Object.entries(DETERMINERS).map(([l, s]) => [l, new Set(s.split(/\s+/))]))

/** German adjectives before a noun always carry an ending: das neue Buch, einem alten Freund. */
const DE_ADJ = /(e|en|er|es|em)$/

/** French and Italian elide the article onto the noun: l’homme, l’amico, un’amica, dell’anno → homme, amico… */
const ELIDED = /^(?:l|d|j|m|t|s|n|c|qu|un|dell|all|dall|nell|sull)['’](\p{L}.*)$/iu

export interface TapPiece {
  text: string // as written, spaces and punctuation included
  pick?: string // the word to look up; none: not tappable (a space)
}

export function tapPieces(text: string, lang: string): TapPiece[] {
  const toks = text.split(/(\s+)/)
  const dets = SETS[lang]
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
    // The noun this determiner goes with: the next word, or in German the next capitalised one, past adjectives
    let noun = -1
    const prev = word(toks[i - 2]).toLowerCase()
    if (dets?.has(w.toLowerCase()) && !endsPhrase(tok) && !AFTER[lang]?.has(prev)) {
      for (let j = i + 2, n = 0; j < toks.length && n < 3; j += 2, n++) {
        const next = word(toks[j])
        if (!next) break
        if (dets.has(next.toLowerCase())) {
          if (endsPhrase(toks[j])) break
          continue // il mio amico, all meine Freunde
        }
        if (lang !== 'de' || /^\p{Lu}/u.test(next)) {
          noun = j
          break
        }
        if (!DE_ADJ.test(next) || endsPhrase(toks[j])) break
      }
    }
    if (noun < 0) {
      out.push({ text: tok, pick: pickOf(w) })
      continue
    }
    out.push({ text: toks.slice(i, noun + 1).join(''), pick: pickOf(word(toks[noun])) })
    i = noun
  }
  return out
}
