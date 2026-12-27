// The exam dates as a calendar file, linked from the exam-dates page ("Add these dates to my calendar").
import exams from '../../data/exams.json';
import site from '../../data/site.json';
import { calendar } from '../../lib/ics';
export function GET() {
  const S = site as any, E = exams as any;
  const body = calendar({ name: `${S.label} exams ${S.examYear}`, domain: S.domain, label: S.label, source: E.source, papers: E.papers, url: `${S.domain}/exam-dates/` });
  return new Response(body, { headers: { 'Content-Type': 'text/calendar; charset=utf-8' } });
}
