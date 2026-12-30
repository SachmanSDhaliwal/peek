# Peek

A link shortener that shows where a link really goes before you visit it.

Short links hide their destination, so you have to trust whoever sent them. Peek follows
the link to its final page and shows you that first.

**Try it: [peek-4sj4.onrender.com](https://peek-4sj4.onrender.com).** It runs on a free plan,
so the first visit after a quiet spell can take about a minute.

[![You can't tell where w.wiki/F goes. Peek shows that it leads to Wikipedia, then Continue opens it.](docs/images/demo.gif)](docs/peek-demo.mp4)

**[Watch the full demo](docs/peek-demo.mp4)** (78 seconds, no sound)

## What it does

- Makes short links, and remembers your recent ones in your own browser.
- Shows the final page before opening anything, even through other link shorteners.
- Warns you if a link leads somewhere private or cannot be checked.
- Counts how many times each link was opened.

## What is interesting inside

- **No lost clicks.** Reading a count, adding 1 and saving it kept only 289 to 502 of 1,000
  clicks sent 20 at a time. Letting Postgres do the adding kept all of them.
- **Following links safely.** The backend opens addresses that strangers choose, so it
  checks that every one is public, including after each redirect, before connecting.
- **Measured speed.** Sharing database connections made previews about 2 times faster, and
  Redis made them about 1.5 times faster again.
- **Redis can fail.** Links still open and clicks still count without it.

It cannot promise a link is safe. It shows where the link led when Peek checked.

## Run it

You need [mise](https://mise.jdx.dev), Postgres and Redis, with both running.

```
bin/setup              # install everything and create the databases
bin/dev                # run it at http://localhost:5173
bin/check              # run the tests and style checks
bin/switch off abc123  # switch off a bad link
```

## Built with

Python and FastAPI, React and TypeScript, Postgres, and Redis.

- [How it works](docs/design.md)
- [What we chose, and why](docs/decisions.md)
