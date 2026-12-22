/** Finds every text the app translates: the literal strings given to `t(…)` in a source file (also both sides of
`t(cond ? 'a' : 'b')`, not the strings inside its `{ vars }`). Used by the test that checks the dictionary. */
export function tKeys(src: string): string[] {
  const keys: string[] = []
  const re = /(?<![\w.$])t\(/g
  let m: RegExpExecArray | null
  while ((m = re.exec(src))) {
    let i = m.index + 2
    let depth = 1 // parentheses
    let braces = 0
    while (i < src.length && depth > 0) {
      const c = src[i]
      if (c === "'" || c === '"' || c === '`') {
        let j = i + 1
        let s = ''
        while (j < src.length && src[j] !== c) {
          if (src[j] === '\\') {
            s += src[j + 1]
            j += 2
          } else s += src[j++]
        }
        // not a value the condition compares with (t(x === 'verb' ? …))
        const compared = /[=!]==?\s*$/.test(src.slice(i - 6, i)) || /^\s*[=!]==?/.test(src.slice(j + 1, j + 6))
        if (depth === 1 && braces === 0 && c !== '`' && !compared) keys.push(s)
        i = j + 1
        continue
      }
      if (c === '(') depth++
      else if (c === ')') depth--
      else if (c === '{') braces++
      else if (c === '}') braces--
      i++
    }
  }
  return keys
}
