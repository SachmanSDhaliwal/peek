/** A P whose round part is an eye, glancing at where the link goes. */
export default function Logo() {
  return (
    <svg className="logo" viewBox="14 6 40 55" aria-hidden="true">
      <path d="M19 27v29" fill="none" stroke="currentColor" strokeWidth="8" strokeLinecap="round" />
      <circle cx="34" cy="26" r="15" fill="none" stroke="currentColor" strokeWidth="8" />
      <circle cx="38" cy="26" r="5.5" fill="currentColor" />
    </svg>
  )
}
