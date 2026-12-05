# Editing startupcookie.com

**Repo:** https://github.com/samclaassen/startupcookie-web (public)
**Live:** https://startupcookie.com

There is no staging site. Anything saved to `main` is live in about 30 seconds.
Nothing is ever lost, any change can be reverted in three clicks (see the bottom).

---

## Finding the page you want to edit

The site is 39 pages. **The URL tells you the file.** Take the part after
startupcookie.com, add `/index.html`.

| Page on the site | File in the repo |
| --- | --- |
| startupcookie.com | `index.html` |
| /about | `about/index.html` |
| /services | `services/index.html` |
| /services/aeo-content | `services/aeo-content/index.html` |
| /case-studies/venn | `case-studies/venn/index.html` |
| /guides/founder-led-content | `guides/founder-led-content/index.html` |

Full list of folders: `about`, `agencies`, `case-studies`, `compare`,
`guides`, `industries`, `press`, `services`.

---

## Common edits that do NOT need HTML

Open **`site-config.js`** in the repo root. It is 21 lines and controls values that
appear across every page:

- `NEXT_OPENING` – the "next slot opens" date in the hero and pricing card. Set to `null` to hide the line.
- `CLIENT_COUNT` – shows "Current roster: 4/8" on the homepage. At `MAX_CLIENTS` the booking buttons switch to "Join the waitlist".
- `MAX_CLIENTS` – roster size.
- `GA4_MEASUREMENT_ID` – paste a `G-XXXXXXXXXX` here once and analytics turns on site-wide. `null` means no tracking.
- `PROMPTWATCH_PROJECT_ID` – turns on PromptWatch visitor analytics (visits from ChatGPT, Claude, Perplexity and other AI tools). `null` switches it off.

Change the value between the quotes, save, done. Do not touch anything else in that file.

AI crawler visits are sent to PromptWatch by `middleware.ts` in the repo root. It
needs `PROMPTWATCH_LOGS_API_KEY` set in Vercel (Project → Settings → Environment
Variables) and does nothing without it.

---

## Editing text (browser, no install)

1. Go to https://github.com/samclaassen/startupcookie-web
2. Press the **`.`** key on its own. A full editor opens in the browser.
3. In the left file list, open the file for your page (see table above).
4. **Cmd + F**, search the wording you want to change, edit it.
5. Click the **Source Control** icon in the far-left toolbar (branching-line icon, blue badge).
6. Type a short message, click **Commit & Push**.

Live in ~30 seconds. The ✓ or ✗ that appears next to your commit on GitHub is
the deploy result — green check means it's on the live site.

**Only edit the sentences.** Leave everything inside `class="..."` alone, that is styling.

---

## Bigger changes (Claude Code)

1. Install [GitHub Desktop](https://desktop.github.com), sign in, **File → Clone repository → startupcookie-web**.
2. Install [Claude Code](https://claude.com/claude-code), point it at the folder.
3. **Always click Fetch origin / Pull origin in GitHub Desktop before you start.**
4. Describe the change in plain English, review it, then Commit and Push.

### Adding, removing or renaming a page

The [All pages](https://startupcookie.com/all-pages/) list, linked in every footer,
is built from `sitemap.xml`. Change both in the same commit:

1. Start a new page from a copy of a similar page, so it keeps the shared footer and its **All pages** link.
2. Add (or remove) the page's `<url>` entry in `sitemap.xml`.
3. Regenerate the list: `node scripts/build-all-pages.mjs` (Node 18+). Commit the updated `all-pages/index.html` with the page.
4. If the page uses styling classes no other page uses, rebuild the stylesheet: `bash scripts/build-css.sh`. Commit `assets/tailwind.css` with the page (see **Styles** below).

`node scripts/build-all-pages.mjs --check` changes nothing. It reports an out-of-date list,
sitemap entries without a page, and pages missing from `sitemap.xml` or the footer link.

### Markdown copies for AI (automatic)

Every page in `sitemap.xml` gets a markdown copy with the same words, e.g.
/case-studies/tofu/ → /case-studies/tofu.md, plus /llms-full.txt with all pages in one
file. Vercel builds them on every deploy (`scripts/build-markdown.mjs`), so there is
nothing to do when you edit text. They are not in the repo.

If you add a page to `llms.txt`, list it like the others with its `(markdown: ….md)` link.
`node scripts/build-markdown.mjs --check` reports pages it can't convert and changes nothing.

### Styles (compiled Tailwind CSS)

Every page loads one compiled stylesheet, `/assets/tailwind.css`. It's built from the
`class="..."` values on every page (Tailwind 3.4.17; settings in `scripts/tailwind/`).
Don't add the Tailwind CDN script back to any page.

- **Editing sentences only:** nothing to do.
- **New page, new layout or new classes:** run `bash scripts/build-css.sh` (Node 18+) and
  commit `assets/tailwind.css` in the same commit.
- `bash scripts/build-css.sh --check` changes nothing. It says whether the committed file
  is out of date.
- Vercel also rebuilds the stylesheet on every deploy, so a forgotten rebuild can't ship an
  unstyled page. Still commit the rebuilt file, so the repo matches the live site.

---

## Preview before it goes live

For anything structural. Vercel builds a preview URL for every branch.

1. In the browser editor, click `main` in the bottom-left, **Create new branch**, name it.
2. Edit and Commit & Push as normal. The live site is untouched.
3. On github.com a banner offers **Compare & pull request**. Click through.
4. The Vercel bot posts a preview link in the pull request. Check it.
5. Happy: **Merge pull request**. Not happy: close it, nothing happened.

If the preview link asks you to sign in to Vercel, tell Sam — that is a
one-toggle fix on his side, not something wrong with your change.

---

## If something breaks

1. Go to https://github.com/samclaassen/startupcookie-web/commits/main
2. Click the change that broke it.
3. **Revert → Create pull request → Merge.**

Back to normal in 30 seconds.

---

## Two rules

1. **Pull before you edit.** Sam works from two machines. The browser editor handles this automatically; in GitHub Desktop click **Fetch origin** first, every time.
2. **Write real commit messages.** `Update pricing headline` is useful in six months. `changes` is not.

---

## IndexNow (Bing and other engines)

`f486dc847fefe9bf4325b14b315d3917.txt` in the repo root is the site's IndexNow key. It's public on purpose; don't delete or rename it. After a page change is live, ping it with:

```bash
node scripts/indexnow.mjs https://startupcookie.com/the-changed-page/
```

Google doesn't use IndexNow. For Google, use Search Console's Request indexing.
