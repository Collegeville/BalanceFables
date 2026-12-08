// BalanceFables: a daily algebra puzzle built around the mistakes that tip the balance.
// Built on FablesCore: this file supplies the settings, the puzzle renderer and the checker.

(function () {
  const LETTERS = ['A', 'B', 'C', 'D'];

  function el(tag, attrs, ...children) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs || {})) {
      if (v == null || v === false) continue;
      if (k === 'class') node.className = v;
      else if (k === 'onclick') node.addEventListener('click', v);
      else if (k === 'disabled') node.disabled = true;
      else node.setAttribute(k, v);
    }
    for (const c of children.flat()) if (c != null && c !== false) node.append(c);
    return node;
  }

  function render(puzzle, area, play) {
    area.append(
      el('p', { class: 'ba-prompt' }, puzzle.prompt),
      el('ul', { class: 'ba-options', 'aria-label': 'Four choices' }, puzzle.choices.map((text, i) => {
        const tried = play.answers.includes(i);
        const reveal = play.done && i === puzzle.answer;
        return el('li', {}, el('button', {
          type: 'button',
          class: ['ba-option', reveal && 'is-answer', tried && !reveal && 'tried'].filter(Boolean).join(' '),
          disabled: play.done || tried,
          'aria-label': `Choice ${LETTERS[i]}: ${text}${reveal ? ', the answer' : tried ? ', already tried' : ''}`,
          onclick: () => play.submit(i),
        }, el('span', { class: 'ba-letter', 'aria-hidden': 'true' }, LETTERS[i]), el('span', { class: 'ba-text' }, text)));
      })));
  }

  Fables.start({
    game: {
      id: 'balancefables',
      name: 'BalanceFables',
      tagline: 'Keep both sides balanced',
      icon: 'icons/icon.svg',
      color: '#14532d',
      colorDark: '#86efac',
      year: 2026,
      maxAttempts: 2,
      url: 'https://collegeville.github.io/BalanceFables/',
      feedbackUrl: 'https://github.com/Collegeville/BalanceFables/issues/new?title=Puzzle%20{id}%20({serial})', // problem reports, from every puzzle
      version: window.BALANCEFABLES_BANK.version, // stamped by the publish; none when opened from disk
      conceptLabels: {
        equations: 'Equations',
        inequalities: 'Inequalities',
        expressions: 'Expressions',
        fractions: 'Fractions',
        radicals: 'Square roots',
        exponents: 'Exponents',
        systems: 'Two equations',
        mixed: 'Mixed',
      },
      help: `
        <h2>How to play</h2>
        <p>Each day brings one algebra question, with four choices. One is right. Each of the other three is exactly what a common slip gives: undoing steps out of order, forgetting to flip an inequality, losing the middle term of (a + b)², cancelling terms instead of factors.</p>
        <p>You get two tries. Afterwards you see why the right answer is right, which mistake led to each wrong choice, and a one-line moral. Every answer was worked out twice, once step by step and once by a computer algebra system.</p>
        <p>Puzzles use real numbers unless they say otherwise, and √ always means the principal (non-negative) root.</p>
        <p>BalanceFables is part of the Fables family of games, which keep people sharp at the skills AI now does quickly, so they can still judge its work.</p>`,
      about: `
        <h2>Why these puzzles</h2>
        <p>BalanceFables is a daily algebra puzzle. Each one is built around a mistake that people make again and again, and the wrong choices are exactly what those mistakes produce.</p>
        <h2>Why now</h2>
        <p>Calculators and AI tools now do algebra in an instant. Knowing whether the answer they hand you is right, and catching the slip when it isn't, still takes a feel for algebra that only practice builds.</p>
        <h2>What you'll learn</h2>
        <ol>
          <li><strong>Balance:</strong> whatever you do to one side, do to the other, undoing steps in reverse order.</li>
          <li><strong>Inequalities:</strong> multiplying or dividing by a negative turns them around.</li>
          <li><strong>Expressions:</strong> distribute to every term, and remember the middle term of (a + b)².</li>
          <li><strong>Fractions:</strong> cancel factors, never terms, and add over a common denominator.</li>
          <li><strong>Roots and powers:</strong> √ is the principal root, and powers add, multiply and flip by their own rules.</li>
          <li><strong>Checking:</strong> squaring or dividing can add or lose answers, so check them in the original.</li>
        </ol>`,
    },

    bank: window.BALANCEFABLES_BANK,
    render,
    check(puzzle, answer) {
      return answer === puzzle.answer ? { correct: true, mark: 'hit' } : { correct: false, mark: 'miss' };
    },
  });
})();
