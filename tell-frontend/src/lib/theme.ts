import { useEffect, useState } from 'react'

export type Theme = 'light' | 'dark'

const KEY = 'tell-theme'

/** The saved choice, else the system's. index.html applies it before the first paint (no flash). */
function initial(): Theme {
  const saved = localStorage.getItem(KEY)
  if (saved === 'light' || saved === 'dark') return saved
  return typeof window.matchMedia === 'function' && window.matchMedia('(prefers-color-scheme: dark)').matches
    ? 'dark'
    : 'light'
}

/** Light/dark theme, stored in localStorage and set as <html data-theme="…">. */
export function useTheme(): [Theme, () => void] {
  const [theme, setTheme] = useState<Theme>(initial)
  useEffect(() => {
    document.documentElement.dataset.theme = theme
  }, [theme])
  const toggle = () =>
    setTheme((t) => {
      const next = t === 'dark' ? 'light' : 'dark'
      localStorage.setItem(KEY, next)
      return next
    })
  return [theme, toggle]
}
