/** TELL's mark: a leaf with its veins and a curled stem. Drawn in currentColor. */
export default function Logo({ size = 28 }: { size?: number }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 40 40"
      fill="none"
      stroke="currentColor"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden
    >
      <path d="M10 30 C10 16 19 7 33 7 C33 21 24 30 10 30 Z" strokeWidth="2.2" fill="currentColor" fillOpacity=".22" />
      <path d="M10 30 L27 13" strokeWidth="1.7" />
      <path d="M15.5 24.5 L21.5 26 M15.5 24.5 L14 18.5 M21 19 L27 20.5 M21 19 L19.5 13" strokeWidth="1.3" />
      <path d="M10 30 C8 33 4.5 33.5 4.5 30.5 C4.5 28.5 7.5 28.5 7.5 30.5" strokeWidth="1.7" />
    </svg>
  )
}
