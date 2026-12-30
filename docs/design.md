# Design

A section moves from "planned" to "built" once it works and is tested.

## What it does (planned)

1. **Shorten:** turn a long link into a short one.
2. **Preview:** clicking a short link shows where it goes, with warnings.
3. **Continue:** pressing Continue counts the click and opens the real page.
4. **Stats:** show how many clicks a link got, and when.

## The pieces

```
Website (React) ──> Backend (FastAPI) ──> Postgres   the permanent record
                                     └──> Redis      fast copies of popular links
```

Built so far: you can shorten, preview and open links on the website, all four pieces run, and
`/api/health` reports whether the backend can reach Postgres and Redis.

## The links table (built)

| column | what it's for |
|---|---|
| `code` | the short code, must be unique |
| `url` | the full link |
| `created_at` | when it was made |
| `clicks` | how many times Continue was pressed |

## Shortening a link (built)

1. Pick a random 6-character code from a-z, A-Z and 0-9 (about 57 billion choices).
2. Try to save it, without checking first.
3. If Postgres refuses because the code is taken, pick another, up to a few tries.

## Opening a link (built)

1. Someone opens `/abc123`, and the website loads the preview page.
2. The page asks the backend where the link goes: `GET /api/links/abc123`.
3. It shows the full link and a Continue button.
4. Continue sends `POST /api/links/abc123/continue`. The backend adds one
   click and replies with a redirect (303), and the browser goes to the real page itself.
5. If the code does not exist, the backend replies with 404.

Continue is a POST because a shared link can only send a GET, so nobody can send a link
that skips the preview.

## What must always be true (planned)

- One short code never points to two different links. (built)
- Clicks are not lost, even when many arrive at once. (built)
- If Redis is down, links still open, only slower.
- The preview never opens a private address, including after a redirect.
- No link opens without first showing where it goes. (built)
- One visitor cannot create unlimited links.
- A link that has been switched off does not open.

## The demo (planned)

10,000 clicks on one link, none lost, with speeds measured with and without Redis.
