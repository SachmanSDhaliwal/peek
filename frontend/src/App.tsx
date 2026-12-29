import Preview from './Preview'
import ShortenForm from './ShortenForm'

export default function App() {
  // "/" is the form. Anything else, such as "/abc123", is a short link.
  const code = window.location.pathname.slice(1)

  return (
    <main>
      <h1>Peek</h1>
      {code ? <Preview code={code} /> : <ShortenForm />}
    </main>
  )
}
