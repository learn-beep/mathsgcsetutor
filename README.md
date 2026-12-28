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

## Oak quick quizzes (branch `oak-quizzes`, 28 December 2026: built, waiting for the API key)
- Topic pages show a short, instantly marked quiz when `quizzes.json` holds questions for that topic slug (`src/components/TopicQuiz.astro`, `src/lib/quiz.ts`, `src/scripts/quiz.js`). With no data the page is unchanged.
- The questions are Oak National Academy's, under the Open Government Licence v3.0, brought in by hand with `scripts/oak_import.py` (three steps: `fetch`, `suggest`, `build`; run it with `--help`). Subject for this site: `maths`, key stage 4.
- Only text-only multiple-choice questions from lessons Oak marks as licence-compatible are kept. Anything with an image is dropped.
- The API key is read from a file outside the repo (`--key-file`) or the `OAK_API_KEY` environment variable. It is never committed and is not needed on Netlify. The download cache `.oak-cache/` is ignored by git.
- The topic-to-unit map (`scripts/oak-map.json`) is corrected by hand after `suggest` and is committed.
