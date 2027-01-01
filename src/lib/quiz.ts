// Quick quizzes on topic pages. The questions are Oak National Academy's (Open Government Licence v3.0),
// brought in by scripts/oak_import.py and kept in data/quizzes.json. Everything is prepared at build time.
import data from '../data/quizzes.json';
import katex from 'katex';
const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const tex = (t: string) => { try { return katex.renderToString(t, { throwOnError: true }); } catch { return esc(t); } };
/** Oak writes maths between $$ … $$ and a gap to fill as {{ }}; the rest is plain text. */
export const rich = (text: string) => String(text).replace(/\{\{\s*\}\}/g, '______').split(/(\$\$[^$]+\$\$)/g)
  .map((part) => (part.length > 4 && part.startsWith('$$') && part.endsWith('$$') ? tex(part.slice(2, -2)) : esc(part))).join('');
export type Quiz = { questions: { q: string; options: string[]; answer: number[]; lesson: number }[]; lessons: string[] };
export function quizFor(slug: string): Quiz | null {
  const t = (data as any).topics?.[slug];
  if (!t || !t.questions?.length) return null;
  return {
    questions: t.questions.map((q: any) => ({ q: rich(q.q), options: q.options.map(rich), answer: q.answer, lesson: q.lesson })),
    lessons: t.lessons.map((l: any) => esc(l.title)),
  };
}
