import { useEffect, useState } from 'react'

type Health = { database: boolean; redis: boolean }

export default function App() {
  const [health, setHealth] = useState<Health | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    fetch('/api/health')
      .then((response) => {
        if (!response.ok) throw new Error('The backend did not answer')
        return response.json()
      })
      .then(setHealth)
      .catch(() => setFailed(true))
  }, [])

  return (
    <main>
      <h1>Peek</h1>
      <p>Short links you can check before you click.</p>
      {failed && <p role="alert">The backend isn't running.</p>}
      {health && (
        <ul>
          <li>Database: {health.database ? 'connected' : 'not connected'}</li>
          <li>Redis: {health.redis ? 'connected' : 'not connected'}</li>
        </ul>
      )}
    </main>
  )
}
