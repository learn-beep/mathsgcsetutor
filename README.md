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
