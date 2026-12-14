// Runs after the build. Marks individual past-paper pages and question-type pages "noindex, follow"
// and takes them out of the sitemap. They stay on the site for students; search engines are pointed
// at the topic, tool and reference pages instead. Added 9 Dec 2026 (see the project doc
// claude/search-drop-search-console-9-dec.md). To undo: remove this script from the build command.
import fs from 'node:fs';
import path from 'node:path';

const DIST = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'dist');
const LOW = /\/(past-papers\/[^/]+|questions\/type\/[^/]+)\/$/;
const TAG = '<meta name="robots" content="noindex, follow" />';
const walk = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((e) => (e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]));

let pages = 0;
for (const f of walk(DIST)) {
  if (!f.endsWith(`${path.sep}index.html`)) continue;
  const url = '/' + path.relative(DIST, path.dirname(f)).split(path.sep).join('/') + '/';
  if (!LOW.test(url)) continue;
  let s = fs.readFileSync(f, 'utf8');
  if (/<meta name="robots"/i.test(s)) continue;
  if (!s.includes('<head>')) throw new Error(`noindex: no <head> in ${f}`);
  fs.writeFileSync(f, s.replace('<head>', `<head>${TAG}`));
  pages++;
}

let removed = 0, kept = 0;
for (const f of fs.readdirSync(DIST)) {
  if (!/^sitemap.*\.xml$/.test(f) || f === 'sitemap-index.xml') continue;
  const p = path.join(DIST, f);
  const s = fs.readFileSync(p, 'utf8');
  const t = s.replace(/<url>\s*<loc>([^<]+)<\/loc>[\s\S]*?<\/url>\s*/g, (m, loc) => {
    if (LOW.test(new URL(loc).pathname)) { removed++; return ''; }
    kept++; return m;
  });
  fs.writeFileSync(p, t);
}
console.log(`noindex: ${pages} pages marked noindex, ${removed} URLs taken out of the sitemap, ${kept} left in it`);
if (pages === 0 || kept === 0) throw new Error('noindex: nothing marked or sitemap emptied; check the patterns');
