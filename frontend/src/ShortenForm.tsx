import { useState, type FormEvent } from 'react'
import { addRecent, clearRecent, loadRecent } from './recentLinks'

export default function ShortenForm() {
  const [longLink, setLongLink] = useState('')
  const [code, setCode] = useState('')
  const [waiting, setWaiting] = useState(false)
  const [error, setError] = useState('')
  const [copied, setCopied] = useState(false)
  const [recent, setRecent] = useState(loadRecent)

  async function shorten(event: FormEvent) {
    event.preventDefault() // Stop the browser from reloading the page.
    setWaiting(true)
    setCode('')
    setCopied(false)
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
        const link = await response.json()
        setCode(link.code)
        setRecent(addRecent(link))
        setLongLink('') // Ready for the next one.
      }
    } catch {
      setError('Something went wrong. Please try again.')
    } finally {
      setWaiting(false)
    }
  }

  const shortLink = `${window.location.origin}/${code}`
  // The newest link is already shown above the list.
  const older = recent.filter((link) => link.code !== code)

  async function copy() {
    try {
      await navigator.clipboard.writeText(shortLink)
      setCopied(true)
    } catch {
      setError("Your browser didn't allow copying. Select the link and copy it yourself.")
    }
  }

  function clearList() {
    clearRecent()
    setRecent([])
  }

  return (
    <>
      <h1>Short links that show where they go before you visit.</h1>
      <form className="shorten" onSubmit={shorten}>
        <label htmlFor="long-link">Long link</label>
        <input
          id="long-link"
          type="url"
          required
          aria-invalid={error !== '' && !code}
          aria-describedby="message"
          placeholder="https://example.com/a-long-page"
          value={longLink}
          onChange={(event) => setLongLink(event.target.value)}
        />
        <button disabled={waiting}>{waiting ? 'Shortening…' : 'Shorten'}</button>
        <p id="message" className="message" role="alert">
          {error}
        </p>
      </form>
      <div className="result" role="status">
        {code && (
          <>
            <p>
              Your short link: <a href={shortLink}>{shortLink}</a>
            </p>
            <button type="button" className="quiet" onClick={copy}>
              {copied ? 'Copied' : 'Copy'}
            </button>
          </>
        )}
      </div>
      {older.length > 0 && (
        <section className="recent">
          <div>
            <h2>Recent links</h2>
            <p>Saved only in this browser.</p>
          </div>
          <button type="button" className="quiet" onClick={clearList}>
            Clear list
          </button>
          <ul>
            {older.map((link) => (
              <li key={link.code}>
                <a href={`/${link.code}`}>{`${window.location.host}/${link.code}`}</a>
                <span title={link.url}>{link.url}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  )
}
