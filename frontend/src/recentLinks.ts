// Remembers the links made in this browser. The list never goes to our backend.

export type Link = { code: string; url: string }

const KEY = 'recent-links'
const MOST = 5

export function loadRecent(): Link[] {
  try {
    const saved = JSON.parse(localStorage.getItem(KEY) ?? '[]')
    return Array.isArray(saved) ? saved.filter((link) => link?.code && link?.url) : []
  } catch {
    return [] // Storage is blocked or damaged, so carry on without a list.
  }
}

/** Put a link at the top of the list, and return the new list. */
export function addRecent(link: Link): Link[] {
  const links = [link, ...loadRecent()].slice(0, MOST)
  try {
    localStorage.setItem(KEY, JSON.stringify(links))
  } catch {
    // Storage is blocked or full. The short link itself still works.
  }
  return links
}

/** Forget the list. The short links themselves keep working. */
export function clearRecent() {
  try {
    localStorage.removeItem(KEY)
  } catch {
    // Storage is blocked, so there is nothing saved to forget.
  }
}
