# Peek

Short links you can check before you click.

Peek shortens links, and every short link shows where it goes before it opens. Click
counts and deeper safety checks are still to come.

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
