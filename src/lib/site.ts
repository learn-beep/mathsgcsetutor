import site from '../data/site.json';

export const cropsOn = (import.meta.env.CROPS ?? process.env.CROPS ?? 'on') !== 'off';
export const S = site as any;
// The four sections of the site. Edexcel GCSE is at the root; the others are built under their own folder.
export const BOARDS: [string, string, string, string][] = [
  ['edexcel', '/', 'Edexcel', 'Edexcel GCSE (1MA1)'],
  ['aqa', '/aqa/', 'AQA', 'AQA GCSE (8300)'],
  ['igcse-edexcel', '/igcse-edexcel/', 'Edexcel IGCSE', 'Edexcel International GCSE (4MA1)'],
  ['igcse-cambridge', '/igcse-cambridge/', 'Cambridge IGCSE', 'Cambridge IGCSE (0580)'],
];
export const STRANDS = ['Number', 'Ratio and proportion', 'Algebra', 'Geometry', 'Probability', 'Statistics'];
export const strandNo = (s: string) => STRANDS.indexOf(s) + 1;
export const hasNonCalc = S.papers.some((p: any[]) => p[3] === false);

export const an = /^[AEIOU]/.test(S.waBoard) ? 'an' : 'a';

export function waLink(context: string): string {
  const msg = `Hi, I'm looking for ${an} ${S.waBoard} Tutor. The student is in Year ..... Their name is ..................... we would like ........ lessons per week, the best two times for tutoring are ................. and ......................`;
  return `https://wa.me/${site.whatsapp}?text=${encodeURIComponent(msg)}`;
}

export function pageTitle(t: string): string {
  return `${t} | ${S.label}`;
}
