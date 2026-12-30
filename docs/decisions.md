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

## 7. A passcode to create links (replaced by 11)

- **Why:** Scammers use open link shorteners. Anyone can still open and preview links.
- **Gave up:** Letting anyone try the whole app without asking.

## 8. Random short codes

- **Why:** With counting (1, 2, 3), strangers could walk through everyone's links. With a
  hash of the link, two people shortening the same page would share a code and its clicks.
- **Gave up:** Shorter, tidier codes that never repeat. Random codes are hard to guess,
  but not truly private.

## 9. Postgres refuses duplicate codes

- **Why:** If we check first and then save, two people can both be told a code is free.
  A unique rule in the database has no gap between checking and saving.
- **Gave up:** A little simplicity. The code must handle a refusal and try again.

## 10. Temporary redirects (302) (replaced by 12)

- **Why:** Browsers may remember a permanent one and skip us, so we would miss clicks and
  could not stop a bad link later.
- **Gave up:** Some speed. Every click makes a trip through Peek.

## 11. Every link shows a preview first, and no passcode

- **Why:** A passcode stops people trying the main feature. Without one, scammers could
  hide bad links behind ours, so no link opens without showing where it goes. We also
  limit how many links each visitor can make, and can switch off a bad one.
- **Gave up:** Instant links. Every visitor has one extra click, and some people will
  still press Continue on a bad link.

## 12. Continue is a POST that replies with a 303 redirect

- **Why:** A link can only send a GET, so no shared address skips the preview. Every
  Continue reaches our backend, so we can count it. 303 means "now GET this other page".
- **Gave up:** Opening a link needs our web page. Simple tools that only follow redirects
  will not reach the real page.

## 13. A black, one-font design built around the destination

- **Why:** On the preview, the site's name is the largest thing on screen and is never cut
  short, because showing where a link goes is the point of Peek. The font is served from
  our own site, so visitors' browsers do not contact a font company.
- **Gave up:** A light version, and a bright brand colour.

## 14. Recent links are saved in the browser, not listed from the database

- **Why:** We have no accounts, so a list from the database would show people each
  other's links. Local storage keeps the list on the browser that made it.
- **Gave up:** The list is lost if you clear your browser, and does not follow you to
  another device. Anyone sharing that browser can see it until
  they press Clear list. The short links still work.

## 15. Postgres adds the clicks, and only Continue counts

- **Why:** Reading the count, adding 1 and saving it loses clicks that arrive together.
  In a test with 1,000 clicks, 20 at a time, that way kept only 299 to 502. Letting
  Postgres do `clicks = clicks + 1` kept all 1,000. Seeing the preview is not a visit.
- **Gave up:** Some speed on very popular links, because their clicks wait in line. We
  also store only a total, not when each click happened.

## 16. Click counts show in recent links, not on the preview

- **Why:** The preview should help people judge where a link goes. A scammer could press
  Continue many times to make a bad link look popular and trusted.
- **Gave up:** The count is not secret. The backend tells anyone who asks about a code.
  It also makes one request for each recent link, which is fine for a list of 5.

## 17. Share database connections, then cache long links in Redis

- **Why:** Opening a connection for every request was the biggest cost. Sharing them made
  previews about 2 times faster and Continue over 3 times. Redis then made previews about
  1.5 times faster again. Long links never change, so a copy cannot be wrong.
- **Gave up:** Simplicity, for a gain we do not need at our size. Redis does not help
  Continue, which must write each click to Postgres. Before using a shared connection we
  check that it still works, which costs a little time.

## 18. Ten new links an hour for each address, and no limit if Redis is down

- **Why:** It stops one program making thousands of links. Redis counts quickly and
  forgets each counter after an hour. If Redis is down, making links matters more than
  the limit, and the preview still protects people.
- **Gave up:** Fairness for people who share an address, such as a school, and some
  strictness: someone with many addresses gets around it, and someone can make 10 links
  just before the hour ends and 10 just after.

## 19. The backend follows links to the final page, checking every address

- **Why:** A short link can hide another short link. Following it means our server opens
  addresses that strangers choose, so it could be tricked into reaching private programs
  (SSRF). Checking only the first address is not enough, because a public site can
  redirect to a private one.
- **Gave up:** Speed, because the first preview waits for other sites. Sites on unusual
  ports or with only an IPv6 address get a "couldn't check" warning. We warn but do not
  block, so people can still press Continue.

## 20. Bad links are switched off, not deleted, and only from the terminal

- **Why:** Deleting a link would free its code, and a new link could get it. Without
  accounts, a button on the website could be pressed by anyone. Switching off also
  removes the copies in Redis, because the reason for caching was that links never change.
- **Gave up:** Convenience. There is no way for visitors to report a link yet, and the
  owner needs terminal access to the live app.

## 21. Follow at most 10 links at once

- **Why:** In a stress test, 80 checks of slow sites made everyone else wait 11.5 seconds,
  because they used every place the backend has. With a limit of 10, others wait about
  1 millisecond.
- **Gave up:** Some previews. When all 10 places are busy, people see "couldn't check".

## 22. One app on Render, with the database on Neon

- **Why:** One app means one address and one thing to put online. It costs nothing to
  start. Render's free database expires after 30 days, and Neon's does not.
- **Gave up:** Speed at first. The free app sleeps after 15 quiet minutes and takes about
  a minute to wake. Staying awake costs $7 a month. Two companies now have to be working.
