# mathsgcsetutor.com

Free GCSE and IGCSE Maths revision site (Higher tier) with a tutor enquiry block. Static Astro site on Netlify.

- `/` Pearson Edexcel GCSE 1MA1 (data in `src/data`)
- `/aqa/` AQA GCSE 8300, `/igcse-edexcel/` Edexcel International GCSE 4MA1, `/igcse-cambridge/` Cambridge IGCSE 0580 (data and settings in `boards/<board>/`)

Build: `npm ci && npm run build` (runs `scripts/build.mjs`, then `scripts/noindex.mjs`). Output in `dist/`.

Data: `scripts/export_gcse.py --board <board> --bank <question bank folder> [--images]` writes the JSON and the WebP crops in `public/img`. Topics are mapped in `scripts/topics_gcse.py`.

Past-paper questions, mark schemes and examiners' comments are © Pearson Education Ltd, AQA and Cambridge University Press & Assessment. Set `CROPS=off` in `netlify.toml` to replace every crop with a link.
