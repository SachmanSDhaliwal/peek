import { useState, type FormEvent } from 'react'

export default function ShortenForm() {
  const [longLink, setLongLink] = useState('')
  const [code, setCode] = useState('')
  const [waiting, setWaiting] = useState(false)
  const [error, setError] = useState('')

  async function shorten(event: FormEvent) {
    event.preventDefault() // Stop the browser from reloading the page.
    setWaiting(true)
    setCode('')
    setError('')
    try {
      const response = await fetch('/api/links', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: longLink }),
      })
      if (response.status === 422) {
        setError("That doesn't look like a web link. It should start with http:// or https://")
      } else if (!response.ok) {
        throw new Error('The backend could not make the link')
      } else {
        setCode((await response.json()).code)
      }
    } catch {
      setError('Something went wrong. Please try again.')
    } finally {
      setWaiting(false)
    }
  }

  const shortLink = `${window.location.origin}/${code}`

  return (
    <>
      <p>Short links that show where they go before you visit.</p>
      <form onSubmit={shorten}>
        <label htmlFor="long-link">Long link</label>
        <input
          id="long-link"
          type="url"
          required
          placeholder="https://example.com/a-long-page"
          value={longLink}
          onChange={(event) => setLongLink(event.target.value)}
        />
        <button disabled={waiting}>{waiting ? 'Shortening…' : 'Shorten'}</button>
      </form>
      {error && <p role="alert">{error}</p>}
      {code && (
        <p role="status">
          Your short link: <a href={shortLink}>{shortLink}</a>
        </p>
      )}
    </>
  )
}
