/** A vertical scale for counts: whole steps of 1, 2 or 5 (×10ⁿ), about four of them, the top a step. */
export function scale(max: number): { top: number; ticks: number[] } {
  const rough = Math.max(1, max / 4)
  const pow = 10 ** Math.floor(Math.log10(rough))
  const step = [1, 2, 5, 10].map((m) => m * pow).find((x) => x >= rough) ?? 10 * pow
  const top = Math.max(step, Math.ceil(max / step) * step)
  const ticks = Array.from({ length: top / step + 1 }, (_, i) => i * step)
  return { top, ticks }
}
