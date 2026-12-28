# Decisions

What we chose, why, and what we gave up. New entries go at the bottom.

## 1. A link shortener with a safety preview

- **Why:** It needs no outside data and works for its very first user.
- **Gave up:** A more unusual idea. Shorteners are common, so the preview, the abuse
  protection and the measurements have to make this one stand out.

## 2. Python and FastAPI for the backend

- **Why:** Python is widely used, and FastAPI is small enough to understand every part.
- **Gave up:** Django's built-in logins and admin page.

## 3. React and TypeScript for the website

- **Why:** The preview and stats are interactive, and TypeScript catches mistakes early.
- **Gave up:** The simplicity of plain pages. This is a second app to build and connect.

## 4. Postgres is the permanent record

- **Why:** It keeps data safely on disk and can refuse a duplicate short code.
- **Gave up:** Some speed, compared with keeping everything in memory.

## 5. Redis for speed

- **Why:** Popular links are looked up again and again. We will measure whether it helps.
- **Gave up:** Simplicity. The same link now lives in two places that could disagree.

## 6. Docker for launch, no Kubernetes

- **Why:** Docker makes what we tested the same as what runs online. A few small
  programs do not need Kubernetes.
- **Gave up:** Nothing yet. Docker comes last, because it uses a lot of memory.

## 7. A passcode to create links

- **Why:** Scammers use open link shorteners. Anyone can still open and preview links.
- **Gave up:** Letting anyone try the whole app without asking.
