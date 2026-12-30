import { useEffect, useState } from 'react'

type Destination = { url: string; status: 'arrived' | 'private' | 'unknown' }

const WARNINGS = {
  arrived: '',
  private: 'Be careful. This link leads to a private address, which is unusual for a shared link.',
  unknown: "Be careful. We couldn't check where this link ends up.",
}

export default function Preview({ code }: { code: string }) {
  const [url, setUrl] = useState('')
  const [destination, setDestination] = useState<Destination | null>(null)
  const [error, setError] = useState('')

  const address = `/api/links/${encodeURIComponent(code)}`

  // Look up the saved link first, then ask the backend to follow it to the end.
  useEffect(() => {
    async function check() {
      const saved = await fetch(address)
      if (saved.status === 404) return setError("This link doesn't exist.")
      if (saved.status === 410) return setError('This link has been switched off.')
      if (!saved.ok) throw new Error('The backend could not look up the link')
      const { url } = await saved.json()
      setUrl(url)

      const followed = await fetch(`${address}/destination`).catch(() => null)
      setDestination(followed?.ok ? await followed.json() : { url, status: 'unknown' })
    }
    check().catch(() => setError('Something went wrong. Please try again.'))
  }, [address])

  if (error) return <h1 role="alert">{error}</h1>
  if (!url || !destination) {
    return (
      <p className="full-link" role="status">
        Checking where this link goes…
      </p>
    )
  }

  const arrived = destination.status === 'arrived'
  const start = new URL(url).hostname
  const end = new URL(destination.url).hostname

  return (
    <>
      <h1 className="destination">
        {arrived ? 'This link goes to' : 'This link starts at'} <strong>{arrived ? end : start}</strong>
      </h1>
      <p className="full-link">{arrived ? destination.url : url}</p>
      {arrived && start !== end && <p className="note">It starts at {start}, which sends you on.</p>}
      {!arrived && (
        <p className="note warning" role="alert">
          {WARNINGS[destination.status]}
        </p>
      )}
      {/* A plain form, so the browser itself follows the redirect. */}
      <form className="continue" method="post" action={`${address}/continue`}>
        <button>Continue</button>
      </form>
    </>
  )
}
