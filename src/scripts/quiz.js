// The quick quiz on a topic page: a round of up to five multiple-choice questions, marked as you go.
// Question and answer text arrives already made safe and typeset (see lib/quiz.ts).
import { celebrate } from './extras.js';
const shuffle = (a) => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

export function initQuiz(sec) {
  const data = JSON.parse(sec.querySelector('.tquiz-data').textContent);
  const body = sec.querySelector('.tquiz-body'), startRow = sec.querySelector('.tquiz-start');
  const N = Math.min(5, data.questions.length);
  let pool = [], round = [], i = 0, score = 0;

  function newRound() {
    if (pool.length < N) pool = shuffle(data.questions.map((_, k) => k));
    round = pool.splice(0, N); i = 0; score = 0; show();
  }
  function show() {
    const q = data.questions[round[i]], need = q.answer.length;
    const order = shuffle(q.options.map((_, k) => k));
    body.innerHTML = `<p class="tquiz-progress">Question ${i + 1} of ${N}</p><p class="tquiz-q">${q.q}</p>${need > 1 ? `<p class="muted">Choose ${need} answers.</p>` : ''}`
      + `<div class="tquiz-options">${order.map((k) => `<button type="button" class="tquiz-opt" data-k="${k}" aria-pressed="false">${q.options[k]}</button>`).join('')}</div>`
      + '<p class="tquiz-feedback" aria-live="polite"></p><div class="btn-row tquiz-actions"></div>';
    const opts = [...body.querySelectorAll('.tquiz-opt')];
    const picked = new Set();
    opts.forEach((b) => b.addEventListener('click', () => {
      const k = Number(b.dataset.k);
      if (picked.has(k)) { picked.delete(k); b.setAttribute('aria-pressed', 'false'); return; }
      picked.add(k); b.setAttribute('aria-pressed', 'true');
      if (picked.size === need) mark(q, opts, picked);
    }));
  }
  function mark(q, opts, picked) {
    const right = new Set(q.answer), ok = [...picked].every((k) => right.has(k));
    if (ok) score++;
    opts.forEach((b) => { const k = Number(b.dataset.k); b.disabled = true; if (right.has(k)) b.classList.add('is-right'); else if (picked.has(k)) b.classList.add('is-wrong'); });
    const from = data.lessons[q.lesson] ? ` <span class="muted">From Oak's lesson "${data.lessons[q.lesson]}".</span>` : '';
    body.querySelector('.tquiz-feedback').innerHTML = (ok ? '<strong>Correct.</strong>' : `<strong>Not quite.</strong> The right answer${right.size > 1 ? 's are' : ' is'} shown in green.`) + from;
    const next = document.createElement('button'); next.type = 'button'; next.className = 'btn btn-accent';
    next.textContent = i < N - 1 ? 'Next question' : 'See my score';
    next.addEventListener('click', () => { if (i < N - 1) { i++; show(); } else finish(); });
    body.querySelector('.tquiz-actions').appendChild(next); next.focus({ preventScroll: true });
  }
  function finish() {
    const msg = score === N ? 'Full marks. You are ready for the exam questions below.' : score >= N * 0.6 ? 'A good start. Have a go at the exam questions below.' : 'Worth another look at this topic. Try another round, then the exam questions below.';
    body.innerHTML = `<p class="tquiz-score">You got <strong>${score} out of ${N}</strong>.</p><p>${msg}</p><div class="btn-row tquiz-actions"></div>`;
    if (data.questions.length > N) {
      const more = document.createElement('button'); more.type = 'button'; more.className = 'btn'; more.textContent = 'Try another round';
      more.addEventListener('click', newRound); body.querySelector('.tquiz-actions').appendChild(more);
    }
    if (score >= N * 0.8) celebrate();
    if (window.gtag) window.gtag('event', 'quiz_done', { score, out_of: N });
  }
  sec.querySelector('[data-start]').addEventListener('click', () => { startRow.hidden = true; body.hidden = false; newRound(); });
}
