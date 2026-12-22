import { useSyncExternalStore } from 'react'

/** Same breakpoint as the desktop layout in styles.css. */
const DESKTOP = '(min-width: 1024px)'

const query = () => (typeof window.matchMedia === 'function' ? window.matchMedia(DESKTOP) : null)

/** True on wide screens (sidebar layout), updated live when the window is resized. */
export function useIsDesktop(): boolean {
  return useSyncExternalStore(
    (onChange) => {
      const m = query()
      m?.addEventListener('change', onChange)
      return () => m?.removeEventListener('change', onChange)
    },
    () => query()?.matches ?? false,
    () => false,
  )
}
