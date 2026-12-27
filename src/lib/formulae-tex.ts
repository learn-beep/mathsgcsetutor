// The formulae behind the names on the formulae-sheet page, typeset at build time with KaTeX.
// Standard results, written by the site and being checked by our tutor. A name with no entry shows as text only.
import katex from 'katex';
const TEX: Record<string, string | string[]> = {
  'Area of a trapezium': 'A = \\tfrac{1}{2}(a + b)h',
  'Volume of a prism': 'V = \\text{area of cross-section} \\times \\text{length}',
  'Circumference of a circle': 'C = 2\\pi r = \\pi d',
  'Area of a circle': 'A = \\pi r^2',
  'Area and circumference of a circle': ['A = \\pi r^2', 'C = 2\\pi r = \\pi d'],
  'The quadratic formula': 'x = \\dfrac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}',
  "Pythagoras' theorem": 'a^2 + b^2 = c^2',
  'sin, cos and tan in a right-angled triangle': ['\\sin x = \\dfrac{\\text{opp}}{\\text{hyp}}', '\\cos x = \\dfrac{\\text{adj}}{\\text{hyp}}', '\\tan x = \\dfrac{\\text{opp}}{\\text{adj}}'],
  'The sine rule': '\\dfrac{a}{\\sin A} = \\dfrac{b}{\\sin B} = \\dfrac{c}{\\sin C}',
  'The cosine rule': 'a^2 = b^2 + c^2 - 2bc\\cos A',
  'Area of a triangle using ½ab sin C': '\\text{Area} = \\tfrac{1}{2}ab\\sin C',
  'Area of a triangle (½bh)': 'A = \\tfrac{1}{2}bh',
  'Compound interest (total accrued)': '\\text{Total accrued} = P\\left(1 + \\dfrac{r}{100}\\right)^{n}',
  'Volume of a cone': 'V = \\tfrac{1}{3}\\pi r^2 h',
  'Volume of a sphere': 'V = \\tfrac{4}{3}\\pi r^3',
  'Volume of a pyramid': 'V = \\tfrac{1}{3} \\times \\text{base area} \\times \\text{height}',
  'Volume of a cylinder': 'V = \\pi r^2 h',
  'Curved surface area of a cone': 'A = \\pi r l',
  'Curved surface area of a cylinder': 'A = 2\\pi r h',
  'Surface area of a sphere': 'A = 4\\pi r^2',
  'Volume and curved surface area of a cylinder': ['V = \\pi r^2 h', '\\text{curved surface area} = 2\\pi r h'],
  'Volume and curved surface area of a cone': ['V = \\tfrac{1}{3}\\pi r^2 h', '\\text{curved surface area} = \\pi r l'],
  'Volume and surface area of a sphere': ['V = \\tfrac{4}{3}\\pi r^3', '\\text{surface area} = 4\\pi r^2'],
  'Sum of an arithmetic series': 'S_n = \\dfrac{n}{2}\\left[2a + (n - 1)d\\right]',
};
// One formula per line, so nothing has to wrap on a phone.
export const texFor = (name: string): string | null => (TEX[name] ? [TEX[name]].flat().map((t) => `<span class="formula-line">${katex.renderToString(t, { throwOnError: true, displayMode: false })}</span>`).join('') : null);
