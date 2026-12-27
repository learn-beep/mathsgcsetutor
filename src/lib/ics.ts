// Calendar-file helpers for the exam-dates pages. All-day events: the board sets the session, the school sets the start time.
const esc = (s: string) => String(s).replace(/\\/g, '\\\\').replace(/;/g, '\\;').replace(/,/g, '\\,').replace(/\r?\n/g, '\\n');
const day = (iso: string, add = 0) => { const t = new Date(iso + 'T12:00:00Z'); t.setUTCDate(t.getUTCDate() + add); return t.toISOString().slice(0, 10).replace(/-/g, ''); };
// Lines longer than 75 octets are folded, as the iCalendar standard asks.
const fold = (line: string) => { const out: string[] = []; let cur = '', n = 0; for (const ch of line) { const b = new TextEncoder().encode(ch).length; if (n + b > 73) { out.push(cur); cur = ' '; n = 1; } cur += ch; n += b; } out.push(cur); return out.join('\r\n'); };
export type Paper = { code: string; name: string; date: string; session: string; length: string; marks: number };
export function calendar(opts: { name: string; domain: string; label: string; source: string; papers: Paper[]; url: string }) {
  const host = new URL(opts.domain).hostname;
  const lines = ['BEGIN:VCALENDAR', 'VERSION:2.0', `PRODID:-//${host}//Exam dates//EN`, 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', `X-WR-CALNAME:${esc(opts.name)}`];
  for (const p of opts.papers) {
    lines.push('BEGIN:VEVENT', `UID:${p.code.replace(/[^A-Za-z0-9]+/g, '-')}-${p.date}@${host}`, `DTSTAMP:${day(p.date)}T000000Z`,
      `DTSTART;VALUE=DATE:${day(p.date)}`, `DTEND;VALUE=DATE:${day(p.date, 1)}`,
      `SUMMARY:${esc(`${opts.label}: ${p.name}`)}`,
      `DESCRIPTION:${esc(`${p.code}. ${p.session} session, ${p.length}, ${p.marks} marks. Your school sets the exact start time, so check with them. Source: ${opts.source}. ${opts.url}`)}`,
      'TRANSP:TRANSPARENT', 'END:VEVENT');
  }
  lines.push('END:VCALENDAR');
  return lines.map(fold).join('\r\n') + '\r\n';
}
