import questions from '../data/questions.json';
import papers from '../data/papers.json';
import topics from '../data/topics.json';
import site from '../data/site.json';

export type Q = (typeof questions)[number];
export type Paper = (typeof papers)[number];
export type Topic = (typeof topics)[number];

export const allQuestions: Q[] = questions as Q[];
export const allPapers: Paper[] = papers as Paper[];
export const allTopics: Topic[] = (topics as Topic[]).filter((t) => t.parts > 0);

export const byId = new Map(allQuestions.map((q) => [q.id, q]));
export const topicByslug = new Map(allTopics.map((t) => [t.slug, t]));
const MONTH: Record<string, number> = { January: 1, March: 3, June: 6, October: 10, November: 11 };
export const seriesKey = (s: string) => Number(s.slice(-4)) * 100 + (MONTH[s.split(' ')[0]] || 0);
export const seriesList: string[] = [...new Set(allPapers.map((p) => p.series))].sort((a, b) => seriesKey(b) - seriesKey(a));
export const firstYear = Math.min(...allPapers.map((p) => p.year));

export function questionsForTopic(slug: string): Q[] {
  return allQuestions.filter((q) => q.topics.includes(slug)).sort((a, b) => seriesKey(b.series) - seriesKey(a.series) || a.paper.localeCompare(b.paper) || a.question.localeCompare(b.question, undefined, { numeric: true }));
}

export const MATERIALS = (site as any).materials as string;
