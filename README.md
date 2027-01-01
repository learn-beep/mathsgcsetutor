# mathsgcsetutor.com

Free GCSE and IGCSE Maths revision site (Higher tier) with a tutor enquiry block. Static Astro site on Netlify.

- `/` Pearson Edexcel GCSE 1MA1 (data in `src/data`)
- `/aqa/` AQA GCSE 8300, `/igcse-edexcel/` Edexcel International GCSE 4MA1, `/igcse-cambridge/` Cambridge IGCSE 0580 (data and settings in `boards/<board>/`)

Build: `npm ci && npm run build` (runs `scripts/build.mjs`, then `scripts/noindex.mjs`). Output in `dist/`.

Data: `scripts/export_gcse.py --board <board> --bank <question bank folder> [--images]` writes the JSON and the WebP crops in `public/img`. Topics are mapped in `scripts/topics_gcse.py`.

Past-paper questions, mark schemes and examiners' comments are © Pearson Education Ltd, AQA and Cambridge University Press & Assessment. Set `CROPS=off` in `netlify.toml` to replace every crop with a link.

## Trial extras (branch `trial/extras-and-explorers`, 27 December 2026)
- **Explorers**: interactive graphs on three topic pages (`src/lib/explorers.ts` maps topic slug to explorer; `src/components/Explorer.astro`; `src/scripts/explorers.js`). JSXGraph is vendored in `public/vendor/jsxgraph-<version>/` and loads only when a student opens an explorer. The wording is the site's own and is flagged "being checked by our tutor".
- **Formulae sheet**: the formulae are typeset at build time with KaTeX (`src/lib/formulae-tex.ts`, keyed by the names in `formulae.json`; a name with no entry shows as text). KaTeX's stylesheet is bundled for that page only.
- **Font**: Atkinson Hyperlegible is served from `public/fonts/` instead of Google Fonts, and the KaTeX stylesheet no longer comes from jsDelivr, so pages make no third-party font or library requests. The privacy page says so.
- **Exam dates**: `/exam-dates/exams.ics` (`src/pages/exam-dates/exams.ics.ts`, `src/lib/ics.ts`) is a calendar file of all-day events, built from `exams.json` for each board.
- **Practice**: a short confetti burst at the end of a round (`src/scripts/extras.js`), skipped for anyone whose device asks for reduced motion.
- **Home screen**: `public/site.webmanifest` and a 512 px icon.
- Do not put board names in `src/scripts/explorers.js` or keep vendored libraries under `src/`: the board builds run `replace.json` over `src/`.

## Oak quick quizzes (branch `oak-quizzes`; question data added 1 January 2027, not yet live)
- Topic pages show a short, instantly marked quiz when `quizzes.json` holds questions for that topic slug (`src/components/TopicQuiz.astro`, `src/lib/quiz.ts`, `src/scripts/quiz.js`). With no data the page is unchanged.
- The questions are Oak National Academy's, under the Open Government Licence v3.0, brought in by hand with `scripts/oak_import.py` (three steps: `fetch`, `suggest`, `build`; run it with `--help`). Subject for this site: `maths`, key stage 4.
- Only text-only multiple-choice questions from lessons Oak marks as licence-compatible are kept. Anything with an image is dropped.
- The API key is read from a file outside the repo (`--key-file`) or the `OAK_API_KEY` environment variable. It is never committed and is not needed on Netlify. The download cache `.oak-cache/` is ignored by git.
- The topic map (`scripts/oak-map.json`) is written by hand (`suggest` only gives a first guess) and is committed. Rebuild: `python3 scripts/oak_import.py build --subject maths --map scripts/oak-map.json --out src/data/quizzes.json`. 43 of 50 topics have a quiz; the board sections show the same quiz where they share the topic slug.
- A map entry is an Oak unit slug, or `unit-slug::pattern` to keep only the lessons of that unit whose title matches the pattern (a regular expression, case ignored). Oak's units are broad, so most entries use a pattern.
- Only exit-quiz questions are used (add `--starter` to `build` for starter quizzes too). A topic with fewer than five usable questions gets no quiz.
- Notes from the first real fetch (1 January 2027): Oak refuses Python's default User-Agent; `limit` is 100 at most and counts lesson rows; for science the subject-wide question list is empty, so the script asks lesson by lesson. The allowance is 1,000 requests per period.
