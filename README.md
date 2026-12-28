# Peek

Short links you can check before you click.

Peek will shorten links, show where a short link really goes, and count clicks. It is
at the very start: only the project setup exists so far.

## Run it

You need [mise](https://mise.jdx.dev), Postgres and Redis, with both running.

```
bin/setup   # install everything and create the databases
bin/dev     # run it at http://localhost:5173
bin/check   # run the tests and style checks
```

## Built with

Python and FastAPI, React and TypeScript, Postgres, and Redis.

- [How it works](docs/design.md)
- [What we chose, and why](docs/decisions.md)
