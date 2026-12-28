# Design

A section moves from "planned" to "built" once it works and is tested.

## What it does (planned)

1. **Shorten:** turn a long link into a short one.
2. **Open:** send anyone who clicks a short link to the real page.
3. **Preview:** show where a short link ends up, with warnings, before you click.
4. **Stats:** show how many clicks a link got, and when.

## The pieces

```
Website (React) ──> Backend (FastAPI) ──> Postgres   the permanent record
                                     └──> Redis      fast copies of popular links
```

Built so far: all four pieces run, and `/api/health` reports whether the backend can
reach Postgres and Redis.

## What must always be true (planned)

- One short code never points to two different links.
- Clicks are not lost, even when many arrive at once.
- If Redis is down, links still open, only slower.
- The preview never opens a private address, including after a redirect.
- Only someone with the passcode can create links.

## The demo (planned)

10,000 clicks on one link, none lost, with speeds measured with and without Redis.
