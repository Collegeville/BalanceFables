# BalanceFables

Keep both sides balanced. A daily algebra puzzle built around the mistakes that tip the balance: undoing steps out of order, forgetting to flip an inequality, losing the middle term of (a + b)², cancelling terms instead of factors, keeping a root that fails the check. Each puzzle has four choices; one is right, and each of the other three is exactly what a named mistake produces. It is part of the Math Fables shelf, aimed at high-school and early-college students and anyone brushing up, and is built on [FablesCore](https://github.com/Collegeville/FablesCore).

> **Spoiler notice:** the puzzles and their answers are open content, and you're welcome to browse them. Reading ahead will spoil your own fun, so play first: [play BalanceFables](https://collegeville.github.io/BalanceFables/).

## Concepts

| Concept | Common mistakes |
| --- | --- |
| Equations (`equations`) | Undoing steps out of order; dividing by a variable and losing x = 0; dropping a case of an absolute value |
| Inequalities (`inequalities`) | Forgetting to flip when multiplying or dividing by a negative; flipping when adding; losing the negative side of a square |
| Expressions (`expressions`) | Distributing to only part of the brackets; losing the middle term of (a + b)²; sign slips in factoring; forgetting the value a cancelled factor forbids |
| Fractions (`fractions`) | Adding tops and bottoms; dividing only one term; cancelling terms instead of factors |
| Square roots (`radicals`) | √(a + b) = √a + √b; √(x²) = x; keeping a root that fails the check; taking a square out without its root |
| Exponents (`exponents`) | (a + b)² = a² + b²; multiplying powers that should add; a negative power made negative; fraction powers |
| Two equations (`systems`) | Adding where subtracting cancels; forgetting to divide; parallel and identical lines |
| Mixed (Sunday capstones) | Several of these at once |

Puzzles use real numbers unless they say otherwise, and √ always means the principal (non-negative) root; Help says so. Every puzzle ends with a one-line moral. Players get two tries.

## Preview

In GitHub Desktop, choose **Repository > Show in Finder** and double-click `index.html`. Add `?date=2026-12-10` to the end of the address to play another day; the bank covers 2026-12-10 through 2027-03-07. To read every puzzle with its answer and explanation, double-click `review.html` instead.

## How the puzzles are made and checked

Nothing is typed as an answer: everything is computed, and computed twice.

- **Templates.** Puzzles come from the templates in `tools/templates.py`: 30 across the seven concepts, ten at each of levels 1 to 3, and 5 Sunday capstones. Each draws a few values from a seeded random stream, works out the right answer step by step, and works out each wrong choice by applying its named mistake. The templates write every label and explanation in plain Unicode (x², √, ≤, −), never by a computer algebra printer.
- **The checker.** `tools/check.py` works out every right answer again, independently, with [sympy](https://www.sympy.org): it solves equations and inequalities over the real numbers, expands, factors and simplifies. It rejects a draw, and draws new values, if the template's answer disagrees with sympy, if a wrong choice is secretly right, or if two choices are equal in words or in value. The build prints how many draws each check rejected.
- **The builder.** `node tools/build-bank.js` (or ask Claude to) plans the weeks, sends every slot to the checker in one batch over stdin, and writes `puzzles/bank.js`. Python 3 is needed, with sympy 1.14.0 (`pip install sympy==1.14.0`).
- **Weeks.** Each week takes two templates from each of levels 1, 2 and 3, spread over the concepts, and climbs from Monday to Saturday by difficulty; Sunday is a capstone that mixes several ideas. In the daily track a template returns only after four weeks, with new values, and no two puzzles anywhere in the bank are alike.
- **Difficulty** is scored from the template's level, its reasoning steps and the number of terms the player handles.
- **The bank** has thirteen weeks of daily puzzles, less the three days before launch (88, from Thursday 2026-12-10 through 2027-03-07) and 103 Unlimited puzzles: three from each template, a fourth from each systems template, and two from each capstone, across every concept and three levels. `test/fixtures/bank-v1.json` pins the first edition: later editions append weeks and Unlimited puzzles and never change a published puzzle, its ID or its number. The three puzzles laid out for the days before launch are held for 2027-03-22, 23 and 24, which makes 91 daily puzzles in the file. **Every day is filled only through 2027-03-07**; after that, FablesCore replays the collection on days without a new puzzle, until more weeks are added.

To add puzzles: add templates, append a new block of weeks and Unlimited slots after the last ones (as CodeFables' editions do), rebuild, and pin the old bank in a new fixture.

## Publishing

`.github/workflows/publish.yml` runs just after midnight US Central every day, on every push to `main`, and on demand. It installs sympy 1.14.0, runs the tests, builds `dist/` with `tools/build-site.js`, and deploys to GitHub Pages. Only daily puzzles through today are published, so tomorrow's answers cannot be read from the site.

## One-time settings

On the GitHub website, in this repo:

1. **Settings > Pages > Source:** choose **GitHub Actions**.
2. **Settings > Actions > General > Workflow permissions:** tick **Allow GitHub Actions to create and approve pull requests**, so the FablesCore update workflow can open pull requests.

## FablesCore

The `fables-core` folder is a copy of FablesCore (see `fables-core/VERSION`). The **Update FablesCore** workflow checks weekly for a newer release and opens a pull request with it.

## Decisions

- sympy is the independent check, pinned to one version so a rebuild gives the same bank everywhere; the bank's text never depends on sympy's printing.
- Real numbers only: no complex numbers in this game.
- Two tries per puzzle.
- The color is a dark forest green, much darker than EarFables' green, so the two don't clash.

## Tests

`npm test` (Node 20 or later, python3 and sympy). It rebuilds the bank, so every answer is checked again, and checks it matches the committed file; checks the bank against the core's rules; checks that every explanation names the mistake behind each wrong choice, that templates don't repeat within four weeks, and that the first edition is unchanged; plants errors to show the checker catches them; and checks the published-site build.

## License

Code is under the [MIT License](LICENSE). Documents, written content, images, audio, and video are under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); see [LICENSE-CONTENT](LICENSE-CONTENT). © 2026 Michael A. Heroux.

## Image policy

No photos or likenesses of any real person, living or dead, appear in this repo or on anything built from it. All images are created together with Claude, so Michael A. Heroux owns them and they are licensed CC BY 4.0. The only exception is Michael himself: his standard professional portrait and an occasional informal photo. Any other exception needs Michael's explicit approval for that specific case. Future contributors, including AI coding sessions, must follow this policy.
