// Which topic pages carry an interactive explorer (see components/Explorer.astro and scripts/explorers.js).
// Wording is the site's own and is being checked by our tutor.
export const EXPLORERS: Record<string, { id: string; title: string; blurb: string; exam?: string }> = {
  'straight-line-graphs': {
    id: 'line', title: 'see what m and c do',
    blurb: 'Every straight line can be written as y = mx + c. Move the sliders and watch what each letter changes.',
    exam: 'to find the equation of a line, work out the gradient first (change in y ÷ change in x), then read off or calculate where it crosses the y-axis.',
  },
  'quadratic-equations': {
    id: 'quadratic', title: 'the graph behind a quadratic',
    blurb: 'Solving a quadratic equation means finding where its graph crosses the x-axis. Change a, b and c and see how many solutions there are.',
    exam: 'if a question says "give your answers to 2 decimal places" or "3 significant figures", the quadratic will not factorise, so use the quadratic formula.',
  },
  'graph-transformations': {
    id: 'transform', title: 'move and flip a graph',
    blurb: 'See what happens to the graph of y = f(x) when you add a number, change x, or put a minus sign in.',
    exam: 'say exactly what happened: "a translation of 3 to the right" or "a reflection in the x-axis". A translation can also be given as a column vector.',
  },
};
