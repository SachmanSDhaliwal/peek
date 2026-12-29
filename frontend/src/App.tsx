import Preview from './Preview'
import ShortenForm from './ShortenForm'

export default function App() {
  // "/" is the form. Anything else, such as "/abc123", is a short link.
  const code = window.location.pathname.slice(1)

  return (
    <>
      <a className="wordmark" href="/">
        Peek
      </a>
      <main>{code ? <Preview code={code} /> : <ShortenForm />}</main>
    </>
  )
}
