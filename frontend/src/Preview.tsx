import { useEffect, useState } from 'react'

export default function Preview({ code }: { code: string }) {
  const [url, setUrl] = useState('')
  const [error, setError] = useState('')

  const address = `/api/links/${encodeURIComponent(code)}`

  // Ask the backend where this link goes, once the page has appeared.
  useEffect(() => {
    fetch(address)
      .then((response) => {
        if (response.status === 404) return setError("This link doesn't exist.")
        if (!response.ok) throw new Error('The backend could not look up the link')
        return response.json().then((link) => setUrl(link.url))
      })
      .catch(() => setError('Something went wrong. Please try again.'))
  }, [address])

  if (error) return <h1 role="alert">{error}</h1>
  if (!url) return <p className="full-link">Checking where this link goes…</p>

  return (
    <>
      <h1 className="destination">
        This link goes to <strong>{new URL(url).hostname}</strong>
      </h1>
      <p className="full-link">{url}</p>
      {/* A plain form, so the browser itself follows the redirect. */}
      <form method="post" action={`${address}/continue`}>
        <button>Continue</button>
      </form>
    </>
  )
}
