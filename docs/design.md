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
| `disabled` | whether the link is switched off |

## Shortening a link (built)

1. Pick a random 6-character code from a-z, A-Z and 0-9 (about 57 billion choices).
2. Try to save it, without checking first.
3. If Postgres refuses because the code is taken, pick another, up to a few tries.

## Opening a link (built)

1. Someone opens `/abc123`, and the website loads the preview page.
2. The page asks the backend where the link goes: `GET /api/links/abc123`.
3. It then asks where the link really ends up (`GET /api/links/abc123/destination`), and
   shows that page, or a warning, with a Continue button.
4. Continue sends `POST /api/links/abc123/continue`. The backend adds one
   click and replies with a redirect (303), and the browser goes to the real page itself.
5. If the code does not exist, the backend replies with 404.

Continue is a POST because a shared link can only send a GET, so nobody can send a link
that skips the preview.

## Finding the final page (built)

The backend visits the link and follows each redirect itself, one at a time. Before every
visit it looks up the site's IP address and stops if it is private. It then connects to
that exact IP address, so the name cannot point somewhere else after the check.

- Limits: 6 visits, 3 seconds each once connected, and only the normal web ports.
- Only 10 links are followed at once. When all 10 places are busy, the preview says it
  could not check, instead of making everyone wait.
- It reads only the headers of a reply, and never shows them to anyone.
- The answer is one of: arrived, private, or unknown. It is kept in Redis for 10 minutes.

It cannot catch everything. A site can send our server to one page and people to another,
change after we look, or redirect using code inside the page, which we do not run.

## Redis (built)

The backend looks for the long link in Redis first. If it is not there, it asks Postgres
and leaves a copy in Redis for an hour. Click counts are never copied, because they keep
changing. If Redis is down, the backend gives up on it quickly and asks Postgres.

Redis also counts how many links each address has made this hour. After 10, the backend
refuses with a 429 ("too many requests"). If Redis is down, there is no limit.

## Switching off a link (built)

`bin/switch off abc123` marks the link as disabled in Postgres and removes its copies from
Redis, so the next preview says it is switched off. `bin/switch on abc123` undoes it.
Continue always checks Postgres, so an old copy could never let anyone through.

## What must always be true (planned)

- One short code never points to two different links. (built)
- Clicks are not lost, even when many arrive at once. (built)
- If Redis is down, links still open, only slower. (built)
- The preview never opens a private address, including after a redirect. (built)
- No link opens without first showing where it goes. (built)
- One visitor cannot create unlimited links, while Redis is running. (built)
- A link that has been switched off does not open. (built)

## Running online (planned)

Render builds the `Dockerfile` and runs it as one app, which serves both the website and
the backend. Render also runs Redis. Neon runs Postgres. `render.yaml` describes the setup.
Every change to `main` goes live, so run `bin/check` before merging.

## Speed

One popular link, 20 requests at a time, 100,000 links in the table, all on one laptop.
Each number is the middle of three runs, in requests per second. Runs varied a lot, so
treat these as rough.

| | Preview | Continue |
|---|---|---|
| New database connection each time | 979 | 500 |
| Shared connections | 1,892 | 1,828 |
| Shared connections and Redis | 2,838 | 1,760 |

All 21,600 clicks sent during the test were counted.
