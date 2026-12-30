import { useEffect, useState } from 'react'
import type { Link } from './recentLinks'

export default function RecentList({ links, onClear }: { links: Link[]; onClear: () => void }) {
  const [clicks, setClicks] = useState<Record<string, number>>({})
  const codes = links.map((link) => link.code).join(',')

  // Counts change all the time, so ask the backend instead of saving them here.
  useEffect(() => {
    for (const code of codes.split(',').filter(Boolean)) {
      fetch(`/api/links/${code}/clicks`)
        .then((response) => (response.ok ? response.json() : Promise.reject()))
        .then((answer) => setClicks((known) => ({ ...known, [code]: answer.clicks })))
        .catch(() => {}) // The list is still useful without a count.
    }
  }, [codes])

  if (links.length === 0) return null

  return (
    <section className="recent">
      <div>
        <h2>Recent links</h2>
        <p>Saved only in this browser.</p>
      </div>
      <button type="button" className="quiet" onClick={onClear}>
        Clear list
      </button>
      <ul>
        {links.map(({ code, url }) => (
          <li key={code}>
            <a href={`/${code}`}>{`${window.location.host}/${code}`}</a>
            <span title={url}>{url}</span>
            <span className="clicks">
              {code in clicks && `${clicks[code]} ${clicks[code] === 1 ? 'click' : 'clicks'}`}
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}
