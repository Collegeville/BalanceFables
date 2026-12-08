"""BalanceFables puzzle templates.

Each template draws a few values from a seeded random stream and returns one multiple-choice
puzzle: the right answer, worked out by the usual steps, and three wrong choices, each the exact
result of a named, common mistake. Nothing here is trusted on its own: tools/check.py works out
every right answer again with sympy (solving, expanding, factoring and simplifying for itself), and
rejects a draw if the two disagree, if a wrong choice is secretly right, or if two choices coincide.

Every label and explanation is written here in plain Unicode, never by sympy's printer. Values are
exact: sympy Rationals and expressions, sympy sets for inequalities, Python sets for lists of
solutions, and text where a choice is a statement.

A template returns a dict:
  title, prompt          what the player reads
  right                  (label, value)
  reason                 why the right answer is right (the start of the explanation)
  wrongs                 three (label, value, mistake)
  moral                  one line
  params                 the drawn values, which check.py uses to work the answer out itself
  steps, size            difficulty inputs: reasoning steps, and how many terms the player handles
"""
from math import gcd

import sympy as sp

x, y = sp.symbols('x y', real=True)
R = sp.Rational
oo = sp.oo
MINUS = '−'
WORDS = {2: 'two', 3: 'three', 4: 'four', 5: 'five'}


class Skip(Exception):
    """This draw can't make a clear puzzle; draw again."""


def need(cond, why):
    if not cond:
        raise Skip(why)


# ---------------------------------------------------------------- formatting (plain Unicode)

SUPS = str.maketrans('0123456789-', '⁰¹²³⁴⁵⁶⁷⁸⁹⁻')


def sup(n):
    return str(n).translate(SUPS)


def num(v):
    """An exact number as text: 7, −3, 25/3, −5/2."""
    v = sp.Rational(v)
    s = str(abs(v.p)) if v.q == 1 else f'{abs(v.p)}/{v.q}'
    return (MINUS if v < 0 else '') + s


def term(c, var):
    """One term with its coefficient, e.g. (3, 'x') -> '3x', (-1, 'x²') -> '−x', (5, '') -> '5'."""
    c = sp.Rational(c)
    if var == '':
        return num(c)
    if c == 1:
        return var
    if c == -1:
        return MINUS + var
    if c.q != 1:
        return f'({num(c)}){var}'
    return f'{num(c)}{var}'


def poly(*terms):
    """Terms [(coef, var), ...] joined with + and −, skipping zeros: poly((2,'x'),(-8,'')) -> '2x − 8'."""
    out = ''
    for c, var in terms:
        c = sp.Rational(c)
        if c == 0:
            continue
        t = term(abs(c), var)
        if not out:
            out = term(c, var)
        else:
            out += (' − ' if c < 0 else ' + ') + t
    return out or '0'


def plus(v):
    """' + 4' or ' − 4', for writing x + 4 or x − 4."""
    v = sp.Rational(v)
    return f' − {num(-v)}' if v < 0 else f' + {num(v)}'


def sol(values):
    """A set of solutions as text: 'x = 2', 'x = 0 or x = 9', 'No solution'."""
    vals = sorted(values)
    if not vals:
        return 'No solution'
    return ' or '.join(f'x = {num(v)}' for v in vals)


OPS = {'<': '<', '>': '>', '<=': '≤', '>=': '≥'}
FLIP = {'<': '>', '>': '<', '<=': '>=', '>=': '<='}
STRICT = {'<': '<=', '<=': '<', '>': '>=', '>=': '>'}


def ray(op, v):
    """The set where x op v, as a sympy interval, and its text."""
    v = sp.Rational(v)
    s = {'<': sp.Interval.open(-oo, v), '<=': sp.Interval(-oo, v), '>': sp.Interval.open(v, oo), '>=': sp.Interval(v, oo)}[op]
    return f'x {OPS[op]} {num(v)}', s


def rel(lhs, op, rhs):
    return {'<': lhs < rhs, '<=': lhs <= rhs, '>': lhs > rhs, '>=': lhs >= rhs}[op]


def pow_text(base, n):
    return f'{base}{sup(n)}'


# ---------------------------------------------------------------- equations

def eq_linear(r):
    a = r.randint(2, 9)
    x0 = r.choice([v for v in range(-6, 13) if v != 0])
    b = r.choice([v for v in range(-15, 16) if v != 0])
    c = a * x0 + b
    bt = num(abs(b))
    return {
        'title': 'Solve it',
        'prompt': f'Solve {a}x{plus(b)} = {num(c)}.',
        'right': (f'x = {num(x0)}', {R(x0)}),
        'reason': f'Undo the steps in reverse: {"subtract" if b > 0 else "add"} {bt} on both sides ({a}x = {num(c - b)}), then divide both sides by {a}.',
        'wrongs': [
            (f'x = {num(R(c + b, a))}', {R(c + b, a)}, f'{"added" if b > 0 else "subtracted"} {bt} instead of {"subtracting" if b > 0 else "adding"} it.'),
            (f'x = {num(c - b)}', {R(c - b)}, f'stopped at {a}x = {num(c - b)} and forgot to divide.'),
            (f'x = {num(R(c, a) - b)}', {R(c, a) - b}, f'divided first, and only the {num(c)}: undo the steps in reverse order, the {bt} first.'),
        ],
        'moral': 'Whatever you do to one side, do to the other, in reverse order.',
        'params': {'a': a, 'b': b, 'c': c}, 'steps': 2, 'size': 3,
    }


def eq_divide_form(r):
    a = r.randint(2, 6)
    x0 = a * r.choice([v for v in range(-5, 9) if v != 0])
    b = r.choice([v for v in range(-9, 10) if v != 0])
    c = x0 // a + b
    return {
        'title': 'Solve it',
        'prompt': f'Solve x/{a}{plus(b)} = {num(c)}.',
        'right': (f'x = {num(x0)}', {R(x0)}),
        'reason': f'Undo the steps in reverse: {"subtract" if b > 0 else "add"} {num(abs(b))} (x/{a} = {num(c - b)}), then multiply both sides by {a}.',
        'wrongs': [
            (f'x = {num(a * c - b)}', {R(a * c - b)}, f'multiplied by {a} first, and only the {num(c)}: undo the steps in reverse order.'),
            (f'x = {num(R(c - b, a))}', {R(c - b, a)}, f'divided by {a} instead of multiplying: dividing by {a} is undone by multiplying.'),
            (f'x = {num(a * (c + b))}', {R(a * (c + b))}, f'{"added" if b > 0 else "subtracted"} {num(abs(b))} instead of {"subtracting" if b > 0 else "adding"} it.'),
        ],
        'moral': 'Undo the last step first.',
        'params': {'a': a, 'b': b, 'c': c}, 'steps': 2, 'size': 3,
    }


def eq_bracket(r):
    a = r.randint(2, 6)
    x0 = r.choice([v for v in range(-6, 10) if v != 0])
    b = r.choice([v for v in range(-8, 9) if v != 0])
    c = a * (x0 + b)
    need(c != 0, 'zero')
    return {
        'title': 'Brackets first',
        'prompt': f'Solve {a}(x{plus(b)}) = {num(c)}.',
        'right': (f'x = {num(x0)}', {R(x0)}),
        'reason': f'Divide both sides by {a}: x{plus(b)} = {num(R(c, a))}. Then {"subtract" if b > 0 else "add"} {num(abs(b))}: x = {num(x0)}. (Or distribute: {a}x{plus(a * b)} = {num(c)}.)',
        'wrongs': [
            (f'x = {num(R(c - b, a))}', {R(c - b, a)}, f'multiplied only the x by {a}, as if it were {a}x{plus(b)}.'),
            (f'x = {num(R(c, a) + b)}', {R(c, a) + b}, f'moved the {num(abs(b))} across without changing its sign.'),
            (f'x = {num(c - a * b)}', {R(c - a * b)}, f'distributed correctly, then forgot to divide by {a}.'),
        ],
        'moral': 'A number outside brackets multiplies everything inside.',
        'params': {'a': a, 'b': b, 'c': c}, 'steps': 2, 'size': 3,
    }


def eq_factor(r):
    k = r.choice([4, 9, 16, 25, 36, 49, 64, 81])
    m = r.choice([1, 1, 2, 3])
    s = int(k ** 0.5)
    lhs = f'{"" if m == 1 else m}x²'
    rhs = f'{m * k}x'
    return {
        'title': 'Don\'t divide by x',
        'prompt': f'Solve {lhs} = {rhs}.',
        'right': (sol({0, k}), {R(0), R(k)}),
        'reason': f'Move everything to one side and factor: {lhs} − {rhs} = {"" if m == 1 else m}x(x − {k}) = 0, so x = 0 or x = {k}.',
        'wrongs': [
            (sol({k}), {R(k)}, 'divided both sides by x, which throws away x = 0.'),
            (sol({s, -s}), {R(s), R(-s)}, f'took a square root of {k} as if the equation were x² = {k}.'),
            (sol({s}), {R(s)}, f'took one square root of {k}, as if the equation were x² = {k}.'),
        ],
        'moral': 'Never divide by something that might be zero: factor instead.',
        'params': {'k': k, 'm': m}, 'steps': 3, 'size': 2,
    }


def eq_abs(r):
    a = r.choice([v for v in range(-8, 9) if v != 0])
    b = r.randint(1, 9)
    need(abs(a) != b, 'a root at zero')
    return {
        'title': 'Both sides of zero',
        'prompt': f'Solve |x{plus(-a)}| = {b}.',
        'right': (sol({a - b, a + b}), {R(a - b), R(a + b)}),
        'reason': f'The distance from x to {num(a)} is {b}, so x{plus(-a)} = {b} or x{plus(-a)} = −{b}: x = {num(a + b)} or x = {num(a - b)}.',
        'wrongs': [
            (sol({a + b}), {R(a + b)}, f'dropped the bars and lost the case x{plus(-a)} = −{b}.'),
            (sol({-a - b, -a + b}), {R(-a - b), R(-a + b)}, f'read the sign inside the bars the wrong way: |x{plus(-a)}| is the distance from {num(a)}, not from {num(-a)}.'),
            (sol({a + b, -(a + b)}), {R(a + b), R(-(a + b))}, 'put ± on the answer instead of on the right-hand side.'),
        ],
        'moral': 'An absolute value equation usually has two answers, one on each side.',
        'params': {'a': a, 'b': b}, 'steps': 3, 'size': 2,
    }


# ---------------------------------------------------------------- inequalities

def ineq_shift(r):
    a = r.choice([v for v in range(-9, 10) if v != 0])
    b = r.randint(-12, 15)
    op = r.choice(list(OPS))
    rl, rs = ray(op, b - a)
    w1 = ray(op, b + a)
    w2 = ray(FLIP[op], b - a)
    w3 = ray(STRICT[op], b - a)
    return {
        'title': 'Keep it balanced',
        'prompt': f'Solve x{plus(a)} {OPS[op]} {num(b)}.',
        'right': (rl, rs),
        'reason': f'{"Subtract" if a > 0 else "Add"} {num(abs(a))} on both sides: x {OPS[op]} {num(b)}{plus(-a)} = {num(b - a)}. Adding or subtracting never turns an inequality around.',
        'wrongs': [
            (w1[0], w1[1], f'moved the {num(abs(a))} across without changing its sign.'),
            (w2[0], w2[1], 'turned the inequality around, but only multiplying or dividing by a negative does that.'),
            (w3[0], w3[1], f'changed {OPS[op]} to {OPS[STRICT[op]]}: whether the end point is included doesn\'t change.'),
        ],
        'moral': 'Adding the same number to both sides keeps an inequality pointing the same way.',
        'params': {'a': a, 'b': b, 'op': op}, 'steps': 1, 'size': 2,
    }


def ineq_flip(r):
    a = r.randint(2, 6)
    b = r.choice([v for v in range(-18, 19) if v != 0])
    op = r.choice(list(OPS))
    v = R(-b, a)
    chk = sp.floor(v) - 1 if FLIP[op] in ('<', '<=') else sp.floor(v) + 1  # a whole number on the right side
    rl, rs = ray(FLIP[op], v)
    w1 = ray(op, v)
    w2 = ray(FLIP[op], -v)
    w3 = ray(op, -v)
    return {
        'title': 'Turn it around',
        'prompt': f'Solve −{a}x {OPS[op]} {num(b)}.',
        'right': (rl, rs),
        'reason': f'Dividing both sides by −{a}, a negative number, turns the inequality around: x {OPS[FLIP[op]]} {num(v)}. Check x = {num(chk)}: −{a} × {num(chk)} = {num(-a * chk)}, which is {OPS[op]} {num(b)}.',
        'wrongs': [
            (w1[0], w1[1], f'divided by −{a} without turning the inequality around.'),
            (w2[0], w2[1], 'dropped the minus sign but turned the inequality around anyway.'),
            (w3[0], w3[1], 'dropped the minus sign.'),
        ],
        'moral': 'Multiply or divide by a negative, and the inequality turns around.',
        'params': {'a': a, 'b': b, 'op': op}, 'steps': 2, 'size': 2,
    }


def ineq_compound(r):
    a = r.randint(2, 5)
    b = r.choice([v for v in range(-9, 10) if v != 0])
    lo = r.randint(-6, 3)
    hi = lo + r.randint(2, 6)
    c, d = a * lo + b, a * hi + b
    return {
        'title': 'Between two numbers',
        'prompt': f'Solve {num(c)} < {a}x{plus(b)} < {num(d)}.',
        'right': (f'{num(lo)} < x < {num(hi)}', sp.Interval.open(lo, hi)),
        'reason': f'Do the same to all three parts: {"subtract" if b > 0 else "add"} {num(abs(b))} ({num(c - b)} < {a}x < {num(d - b)}), then divide by {a}.',
        'wrongs': [
            (f'{num(R(c, a))} < x < {num(hi)}', sp.Interval.open(R(c, a), hi), f'{"subtracted" if b > 0 else "added"} {num(abs(b))} on the right but not the left.'),
            (f'{num(c - b)} < x < {num(d - b)}', sp.Interval.open(c - b, d - b), f'forgot to divide by {a}.'),
            (f'{num(R(c + b, a))} < x < {num(R(d + b, a))}', sp.Interval.open(R(c + b, a), R(d + b, a)), f'moved the {num(abs(b))} with the wrong sign.'),
        ],
        'moral': 'A double inequality is three sides to keep in balance.',
        'params': {'a': a, 'b': b, 'c': c, 'd': d}, 'steps': 2, 'size': 3,
    }


def ineq_square(r):
    k = r.randint(2, 9)
    op = r.choice(list(OPS))
    strict = op in ('<', '>')
    o = OPS[op if op in ('<', '<=') else FLIP[op]]  # the "less than" form of the sign, < or ≤
    inside = sp.Interval(-k, k, strict, strict)
    outside = sp.Union(sp.Interval(-oo, -k, True, strict), sp.Interval(k, oo, strict, True))
    within = (f'−{k} {o} x {o} {k}', inside)
    beyond = (f'x {o} −{k} or x {OPS[FLIP[op] if op in ("<", "<=") else op]} {k}', outside)
    if op in ('<', '<='):
        right, flipped = within, beyond
        reason = f'x² {OPS[op]} {k * k} means x is {"less than" if strict else "at most"} {k} from zero, on either side. Check x = −{k + 1}: (−{k + 1})² = {(k + 1) ** 2}, which is too big.'
    else:
        right, flipped = beyond, within
        reason = f'x² {OPS[op]} {k * k} means x is {"more than" if strict else "at least"} {k} from zero, on either side. Check x = −{k + 1}: (−{k + 1})² = {(k + 1) ** 2}, which is {OPS[op]} {k * k}.'
    lost = ray(op, k)
    half = (f'0 {o} x {o} {k}', sp.Interval(0, k, strict, strict)) if op in ('<', '<=') else (f'x {OPS[op]} −{k}', ray(op, -k)[1])
    return {
        'title': 'Square both ways',
        'prompt': f'For real numbers, solve x² {OPS[op]} {k * k}.',
        'right': right, 'reason': reason,
        'wrongs': [
            (lost[0], lost[1], 'took the square root of both sides and lost the negative side.'),
            (flipped[0], flipped[1], 'turned the region inside out: squares are small near zero and big far from it.'),
            (half[0], half[1], 'kept only one edge, ' + ('starting at 0.' if op in ('<', '<=') else f'−{k}.')),
        ],
        'moral': 'A square hides the sign: think about both sides of zero.',
        'params': {'k': k, 'op': op}, 'steps': 3, 'size': 2,
    }


# ---------------------------------------------------------------- expressions

def expr_distribute(r):
    k = r.choice([v for v in range(-9, 10) if v not in (-1, 0, 1)])
    m = r.choice([v for v in range(-9, 10) if v != 0])
    return {
        'title': 'Every term',
        'prompt': f'Expand {num(k)}(x{plus(m)}).',
        'right': (poly((k, 'x'), (k * m, '')), k * x + k * m),
        'reason': f'The {num(k)} multiplies every term inside: {num(k)} · x = {term(k, "x")}, and {num(k)} · {num(m) if m > 0 else "(" + num(m) + ")"} = {num(k * m)}.',
        'wrongs': [
            (poly((k, 'x'), (m, '')), k * x + m, 'multiplied only the x.'),
            (poly((1, 'x'), (k * m, '')), x + k * m, f'multiplied only the {num(m)}.'),
            (poly((k, 'x'), (k + m, '')), k * x + k + m, f'added {num(k)} to the {num(m)} instead of multiplying.'),
        ],
        'moral': 'Distribute to every term in the brackets.',
        'params': {'k': k, 'm': m}, 'steps': 1, 'size': 2,
    }


def expr_collect(r):
    a, c = r.randint(2, 9), r.randint(1, 9)
    b, d = r.randint(1, 15), r.randint(1, 15)
    need(b != d, 'equal')
    return {
        'title': 'Like terms',
        'prompt': f'Simplify {a}x + {b} + {term(c, "x")} − {d}.',
        'right': (poly((a + c, 'x'), (b - d, '')), (a + c) * x + b - d),
        'reason': f'Add the x terms ({a}x + {term(c, "x")} = {a + c}x) and the numbers ({b} − {d} = {num(b - d)}) separately.',
        'wrongs': [
            (poly((a + c + b - d, 'x')), (a + c + b - d) * x, 'added the numbers into the x terms, but they aren\'t like terms.'),
            (poly((a + c, 'x'), (b + d, '')), (a + c) * x + b + d, f'lost the minus sign on the {d}.'),
            (poly((a + c, 'x²'), (b - d, '')), (a + c) * x ** 2 + b - d, 'turned x + x into x², but adding x\'s counts them; it doesn\'t multiply.'),
        ],
        'moral': 'Combine only like terms: x\'s with x\'s, numbers with numbers.',
        'params': {'a': a, 'b': b, 'c': c, 'd': d}, 'steps': 1, 'size': 4,
    }


def expr_square(r):
    c = r.choice([1, 1, 1, 2, 3])
    a = r.choice([v for v in range(-9, 10) if v != 0])
    inner = f'{term(c, "x")}{plus(a)}'
    return {
        'title': 'The middle term',
        'prompt': f'Expand ({inner})².',
        'right': (poly((c * c, 'x²'), (2 * c * a, 'x'), (a * a, '')), (c * x + a) ** 2),
        'reason': f'({inner})({inner}) gives {term(c * c, "x²")}{plus(c * a)[:3]}{term(abs(c * a), "x")}{plus(c * a)[:3]}{term(abs(c * a), "x")} + {a * a}: the two middle terms are easy to forget.',
        'wrongs': [
            (poly((c * c, 'x²'), (a * a, '')), c * c * x ** 2 + a * a, 'squared each term and lost the middle terms.'),
            (poly((c * c, 'x²'), (c * a, 'x'), (a * a, '')), c * c * x ** 2 + c * a * x + a * a, 'counted the middle term once.'),
            (poly((c * c, 'x²'), (2 * c * a, 'x'), (2 * abs(a), '')), c * c * x ** 2 + 2 * c * a * x + 2 * abs(a), f'doubled the {num(abs(a))} instead of squaring it.'),
        ],
        'moral': 'A square of a sum has a middle term: (a + b)² = a² + 2ab + b².',
        'params': {'c': c, 'a': a}, 'steps': 2, 'size': 3,
    }


def expr_factor(r):
    p = r.choice([v for v in range(-9, 10) if v != 0])
    q = r.choice([v for v in range(-9, 10) if v != 0])
    need(abs(p) != abs(q) and p * q not in (p, q), 'too alike')
    f = lambda a, b: f'(x{plus(a)})(x{plus(b)})'
    return {
        'title': 'Factor it',
        'prompt': f'Factor {poly((1, "x²"), (p + q, "x"), (p * q, ""))}.',
        'right': (f(p, q), (x + p) * (x + q)),
        'reason': f'Find two numbers that multiply to {num(p * q)} and add to {num(p + q)}: {num(p)} and {num(q)}. Check: {f(p, q)} expands back.',
        'wrongs': [
            (f(-p, -q), (x - p) * (x - q), 'got both signs backwards: the numbers that add to the middle coefficient go into the factors as they are.'),
            (f(p, -q), (x + p) * (x - q), 'got one sign wrong, so the middle term doesn\'t come out right.'),
            (f(p * q, 1), (x + p * q) * (x + 1), f'used the constant {num(p * q)} as one of the numbers.'),
        ],
        'moral': 'Check a factoring by expanding it back.',
        'params': {'p': p, 'q': q}, 'steps': 3, 'size': 3,
    }


def expr_domain(r):
    a = r.randint(2, 12)
    s = r.choice([1, -1])
    # (x² − a²)/(x − s·a) = x + s·a, for x ≠ s·a
    den = f'x{plus(-s * a)}'
    keep = f'x{plus(s * a)}'
    other = f'x{plus(-s * a)}'
    return {
        'title': 'Cancel with care',
        'prompt': f'Which is exactly equal to (x² − {a * a})/({den})?',
        'right': (f'{keep}, for x ≠ {num(s * a)}', (x + s * a, frozenset({R(s * a)}))),
        'reason': f'x² − {a * a} = (x − {a})(x + {a}), so the fraction is {keep}, except at x = {num(s * a)}, where it is 0/0 and undefined.',
        'wrongs': [
            (f'{keep}, for every x', (x + s * a, frozenset()), f'forgot that the original is undefined at x = {num(s * a)}.'),
            (f'{other}, for x ≠ {num(s * a)}', (x - s * a, frozenset({R(s * a)})), 'cancelled the wrong factor.'),
            (f'x² − {a}', (x ** 2 - a, frozenset()), f'cancelled the x² with x and {a * a} with {a} as if they were factors, but they are terms.'),
        ],
        'moral': 'Cancelling a factor hides the value where it was zero.',
        'params': {'a': a, 's': s}, 'steps': 3, 'size': 3,
    }


# ---------------------------------------------------------------- fractions

def frac_add(r):
    b, d = r.sample([2, 3, 4, 5, 6, 7, 8, 9, 10], 2)
    a, c = r.randint(1, b - 1), r.randint(1, d - 1)
    need(gcd(a, b) == 1 and gcd(c, d) == 1, 'not in lowest terms')
    right = R(a, b) + R(c, d)
    return {
        'title': 'Add the fractions',
        'prompt': f'What is {a}/{b} + {c}/{d}?',
        'right': (num(right), right),
        'reason': f'Over a common denominator: {a}/{b} + {c}/{d} = {a * d}/{b * d} + {c * b}/{b * d} = {a * d + c * b}/{b * d}' + (f' = {num(right)}.' if right != R(a * d + c * b, b * d) or right.q != b * d else '.'),
        'wrongs': [
            (num(R(a + c, b + d)), R(a + c, b + d), 'added the tops and added the bottoms.'),
            (num(R(a + c, b * d)), R(a + c, b * d), f'multiplied the bottoms but didn\'t scale the tops to match.'),
            (num(R(a * c, b * d)), R(a * c, b * d), 'multiplied the fractions instead of adding them.'),
        ],
        'moral': 'Fractions add over a common denominator, never top plus top over bottom plus bottom.',
        'params': {'a': a, 'b': b, 'c': c, 'd': d}, 'steps': 2, 'size': 2,
    }


def frac_split(r):
    d = r.randint(2, 7)
    k = r.choice([v for v in range(-9, 10) if v != 0])
    top = f'x{plus(k * d)}'
    return {
        'title': 'Divide every term',
        'prompt': f'Which equals ({top})/{d}?',
        'right': (f'x/{d}{plus(k)}', x / d + k),
        'reason': f'Dividing the top by {d} divides every term: x/{d} and {num(k * d)}/{d} = {num(k)}.',
        'wrongs': [
            (f'x{plus(k)}', x + k, f'divided only the {num(abs(k * d))} by {d}.'),
            (f'x/{d}{plus(k * d)}', x / d + k * d, 'divided only the x.'),
            (f'{d}x{plus(k * d * d)}', d * x + k * d * d, f'multiplied by {d} instead of dividing.'),
        ],
        'moral': 'A fraction bar divides the whole top, every term of it.',
        'params': {'d': d, 'k': k}, 'steps': 1, 'size': 2,
    }


def frac_solve(r):
    a, b = r.sample([2, 3, 4, 5, 6], 2)
    lcm = a * b // gcd(a, b)
    x0 = lcm * r.randint(1, 4)
    c = x0 // a + x0 // b
    return {
        'title': 'Clear the fractions',
        'prompt': f'Solve x/{a} + x/{b} = {c}.',
        'right': (f'x = {num(x0)}', {R(x0)}),
        'reason': f'Multiply every term by {lcm}: {lcm // a}x + {lcm // b}x = {c * lcm}, so {lcm // a + lcm // b}x = {c * lcm} and x = {num(x0)}.',
        'wrongs': [
            (f'x = {num(c * (a + b))}', {R(c * (a + b))}, f'added the bottoms, as if x/{a} + x/{b} were x/{a + b}.'),
            (f'x = {num(R(a * b * c, 2))}', {R(a * b * c, 2)}, f'added the fractions as 2x/{a * b}: the tops need scaling first.'),
            (f'x = {num(R(c, a + b))}', {R(c, a + b)}, f'multiplied the left side by {a * b} but not the {c}.'),
        ],
        'moral': 'Multiply every term, on both sides, to clear fractions.',
        'params': {'a': a, 'b': b, 'c': c}, 'steps': 3, 'size': 3,
    }


def frac_terms(r):
    a, b = r.sample([v for v in range(-9, 10) if v != 0], 2)
    need(1 + b != 0, 'zero bottom')
    return {
        'title': 'Terms aren\'t factors',
        'prompt': f'Which is exactly equal to (x{plus(a)})/(x{plus(b)})?',
        'right': ('It can\'t be simplified', (x + a) / (x + b)),
        'reason': f'The top and bottom share no factor: x{plus(a)} and x{plus(b)} are sums, and you can only cancel factors that multiply. It isn\'t even a constant: at x = 0 it is {num(R(a, b))}, and at x = 1 it is {num(R(1 + a, 1 + b))}.',
        'wrongs': [
            (num(R(a, b)), R(a, b), 'cancelled the x\'s, but they are terms of a sum, not factors.'),
            (f'1{plus(R(a, b))}', 1 + R(a, b), 'split the fraction over the bottom\'s terms; only a sum on top can be split.'),
            (num(R(1 + a, 1 + b)), R(1 + a, 1 + b), 'divided the x\'s by x but not the numbers: that\'s only its value at x = 1.'),
        ],
        'moral': 'Cancel factors, never terms.',
        'params': {'a': a, 'b': b}, 'steps': 2, 'size': 2,
    }


# ---------------------------------------------------------------- radicals

def rad_sum(r):
    p, q = r.sample(range(2, 13), 2)
    m, n = p * p, q * q
    s = m + n
    rt = sp.sqrt(s)
    root_label = num(rt) if rt.is_Integer else f'√{s}'
    return {
        'title': 'Roots don\'t add',
        'prompt': f'What is √{m} + √{n}?',
        'right': (str(p + q), sp.Integer(p + q)),
        'reason': f'Take each root first: √{m} = {p} and √{n} = {q}, so the sum is {p + q}.',
        'wrongs': [
            (root_label, rt, f'added under one root: √({m} + {n}) isn\'t √{m} + √{n}.'),
            (str(s), sp.Integer(s), 'added the numbers and forgot the roots.'),
            (str(p * q), sp.Integer(p * q), 'multiplied the roots instead of adding them.'),
        ],
        'moral': 'A square root of a sum isn\'t the sum of the square roots.',
        'params': {'m': m, 'n': n}, 'steps': 1, 'size': 2,
    }


def rad_principal(r):
    k = r.randint(2, 20)
    form = r.choice(['direct', 'given'])
    prompt = f'For real numbers, what is √((−{k})²)?' if form == 'direct' else f'For real numbers, if x = −{k}, what is √(x²)?'
    return {
        'title': 'The principal root',
        'prompt': prompt,
        'right': (str(k), sp.Integer(k)),
        'reason': f'(−{k})² = {k * k}, and √{k * k} = {k}: the √ sign means the principal, non-negative root. In general √(x²) = |x|.',
        'wrongs': [
            (f'−{k}', sp.Integer(-k), 'undid the square and the root as if they cancel, but √ never gives a negative number.'),
            (f'{k} or −{k}', frozenset({R(k), R(-k)}), f'both square to {k * k}, but √{k * k} names only the principal root, {k}.'),
            (str(k * k), sp.Integer(k * k), 'squared but didn\'t take the root.'),
        ],
        'moral': '√(x²) is |x|, not x.',
        'params': {'k': k}, 'steps': 2, 'size': 1,
    }


def rad_extraneous(r):
    q = r.randint(-3, 4)
    rv = r.randint(max(-q, -6) + 1, 8)
    re_ = 1 - 2 * q - rv
    need(re_ + q < 0 and re_ != rv, 'no extraneous root')
    p = q * q - rv * re_
    need(p != 0, 'p is zero')
    return {
        'title': 'Check the roots',
        'prompt': f'Solve √(x{plus(p)}) = x{plus(q) if q else ""}.',
        'right': (sol({rv}), {R(rv)}),
        'reason': f'Squaring gives x{plus(p)} = (x{plus(q) if q else ""})², so x = {num(rv)} or x = {num(re_)}. Check x = {num(re_)}: the left side is √{(re_ + q) ** 2} = {abs(re_ + q)}, the principal root, while the right side is {num(re_ + q)}. Only x = {num(rv)} works.',
        'wrongs': [
            (sol({rv, re_}), {R(rv), R(re_)}, 'kept both roots without checking them.'),
            (sol({re_}), {R(re_)}, 'kept the root that fails the check.'),
            ('No solution', set(), f'checked x = {num(rv)} with a negative square root, but √ means the principal root.'),
        ],
        'moral': 'Squaring both sides can add false answers: check each one in the original.',
        'params': {'p': p, 'q': q}, 'steps': 4, 'size': 3,
    }


def rad_simplify(r):
    k = r.choice([2, 3, 5, 6, 7])
    s = r.randint(2, 6)
    n = s * s * k
    return {
        'title': 'Simplify the root',
        'prompt': f'Which equals √{n}?',
        'right': (f'{s}√{k}', s * sp.sqrt(k)),
        'reason': f'{n} = {s * s} × {k}, and {s * s} is a square: √{n} = √{s * s} × √{k} = {s}√{k}.',
        'wrongs': [
            (f'{s * s}√{k}', s * s * sp.sqrt(k), f'took the {s * s} out from under the root without taking its root.'),
            (f'{s} + √{k}', s + sp.sqrt(k), 'turned the product into a sum.'),
            (f'{k}√{s}', k * sp.sqrt(s), 'swapped which factor is the square.'),
        ],
        'moral': 'Take out squares as their roots: √(a²b) = a√b.',
        'params': {'n': n}, 'steps': 2, 'size': 2,
    }


# ---------------------------------------------------------------- exponents

def exp_product(r):
    a, b = r.sample(range(2, 8), 2)
    if a < b:
        a, b = b, a
    base = r.choice(['x', 'x', '2', '3', '5', '10'])
    B = x if base == 'x' else sp.Integer(base)
    return {
        'title': 'Same base',
        'prompt': f'Which equals {pow_text(base, a)} · {pow_text(base, b)}?',
        'right': (pow_text(base, a + b), B ** (a + b)),
        'reason': f'{pow_text(base, a)} has {a} factors of {base} and {pow_text(base, b)} has {b} more, so the product has {a + b}: add the powers.',
        'wrongs': [
            (pow_text(base, a * b), B ** (a * b), 'multiplied the powers.'),
            ((f'2{pow_text(base, a + b)}' if base == 'x' else pow_text(int(base) ** 2, a + b)), (2 * B ** (a + b) if base == 'x' else (B * B) ** (a + b)),
             'multiplied the bases too.' if base != 'x' else 'added the x\'s into 2x as well.'),
            (pow_text(base, a - b), B ** (a - b), 'subtracted the powers, which is for dividing.'),
        ],
        'moral': 'Same base, multiplying: add the powers.',
        'params': {'a': a, 'b': b, 'base': base}, 'steps': 1, 'size': 2,
    }


def exp_negative(r):
    a = r.randint(2, 10)
    n = r.randint(2, 3)
    return {
        'title': 'A negative power',
        'prompt': f'What is {a}{sup(-n)}?',
        'right': (f'1/{a ** n}', R(1, a ** n)),
        'reason': f'A negative power means one over the positive power: {a}{sup(-n)} = 1/{a}{sup(n)} = 1/{a ** n}.',
        'wrongs': [
            (f'−{a ** n}', sp.Integer(-a ** n), 'made the answer negative, but a negative power means a reciprocal.'),
            (f'−{a * n}', sp.Integer(-a * n), 'multiplied the base by the power.'),
            (f'1/{a * n}', R(1, a * n), f'took the reciprocal of {a} × {n} instead of {a}{sup(n)}.'),
        ],
        'moral': 'A negative power flips the number over; it doesn\'t make it negative.',
        'params': {'a': a, 'n': n}, 'steps': 1, 'size': 1,
    }


def exp_sum_square(r):
    m, n = r.sample(range(2, 10), 2)
    return {
        'title': 'Square the sum',
        'prompt': f'What is ({m} + {n})²?',
        'right': (str((m + n) ** 2), sp.Integer((m + n) ** 2)),
        'reason': f'Add first: {m} + {n} = {m + n}, and {m + n}² = {(m + n) ** 2}. As a check, {m}² + 2·{m}·{n} + {n}² = {m * m} + {2 * m * n} + {n * n} = {(m + n) ** 2}.',
        'wrongs': [
            (str(m * m + n * n), sp.Integer(m * m + n * n), f'squared each number and lost the middle term, 2·{m}·{n}.'),
            (str(m * m + m * n + n * n), sp.Integer(m * m + m * n + n * n), 'counted the middle term once.'),
            (str(2 * (m + n)), sp.Integer(2 * (m + n)), 'doubled instead of squaring.'),
        ],
        'moral': '(a + b)² isn\'t a² + b²: there\'s a middle term.',
        'params': {'m': m, 'n': n}, 'steps': 1, 'size': 2,
    }


def exp_power_power(r):
    a, b = r.sample(range(2, 6), 2)
    return {
        'title': 'A power of a power',
        'prompt': f'Which equals (x{sup(a)}){sup(b)}?',
        'right': (f'x{sup(a * b)}', x ** (a * b)),
        'reason': f'(x{sup(a)}){sup(b)} is x{sup(a)} multiplied {WORDS.get(b, str(b))} times, so the powers multiply: {a} × {b} = {a * b}.',
        'wrongs': [
            (f'x{sup(a + b)}', x ** (a + b), f'added the powers, which is for multiplying x{sup(a)} by x{sup(b)}.'),
            (f'x{sup(a ** b)}', x ** (a ** b), f'raised the power {a} to the power {b}.'),
            (f'{b}x{sup(a)}', b * x ** a, f'multiplied by {b} instead of raising to the power {b}.'),
        ],
        'moral': 'A power of a power: multiply the powers.',
        'params': {'a': a, 'b': b}, 'steps': 1, 'size': 2,
    }


def exp_fraction(r):
    root = r.randint(2, 6)
    n = r.choice([2, 3])
    m = r.choice([v for v in range(2, 6) if gcd(v, n) == 1])
    base = root ** n
    need(base <= 216 and root ** m <= 1000, 'too big')
    return {
        'title': 'A fraction as a power',
        'prompt': f'What is {base}^({m}/{n})?',
        'right': (str(root ** m), sp.Integer(root ** m)),
        'reason': f'The bottom of the power is a root and the top a power: the {"square" if n == 2 else "cube"} root of {base} is {root}, and {root}{sup(m) if m > 1 else ""} = {root ** m}.',
        'wrongs': [
            (num(R(base * m, n)), R(base * m, n), f'multiplied {base} by {m}/{n}.'),
            (str(root * m), sp.Integer(root * m), f'took the root, then multiplied by {m} instead of raising to the power {m}.'),
            (num(R(base ** m, n)), R(base ** m, n), f'raised {base} to the power {m}, then divided by {n} instead of taking a root.'),
        ],
        'moral': 'In a fraction power, the bottom is a root and the top is a power.',
        'params': {'base': base, 'm': m, 'n': n}, 'steps': 2, 'size': 1,
    }


# ---------------------------------------------------------------- systems

def sys_sum_diff(r):
    x0, y0 = r.sample([v for v in range(-6, 13) if v != 0], 2)
    s, d = x0 + y0, x0 - y0
    ask = r.choice(['x', 'y'])
    right = x0 if ask == 'x' else y0
    other = y0 if ask == 'x' else x0
    return {
        'title': 'Two equations',
        'prompt': f'x + y = {num(s)} and x − y = {num(d)}. What is {ask}?',
        'right': (f'{ask} = {num(right)}', R(right)),
        'reason': (f'Add the equations: 2x = {num(s + d)}, so x = {num(x0)}.' if ask == 'x'
                   else f'Subtract the second from the first: 2y = {num(s - d)}, so y = {num(y0)}.'),
        'wrongs': [
            (f'{ask} = {num(other)}', R(other), f'that\'s {"y" if ask == "x" else "x"}.'),
            (f'{ask} = {num(s + d if ask == "x" else s - d)}', R(s + d if ask == 'x' else s - d), 'combined the equations but forgot to halve.'),
            (f'{ask} = {num(R(s, 2))}', R(s, 2), 'halved the first equation alone, as if x and y were equal.'),
        ],
        'moral': 'Add or subtract whole equations to make one letter vanish.',
        'params': {'s': s, 'd': d, 'ask': ask}, 'steps': 2, 'size': 4,
    }


def sys_eliminate(r):
    a = r.randint(2, 5)
    x0, y0 = r.choice([v for v in range(-6, 10) if v != 0]), r.randint(-6, 9)
    s, t = x0 + y0, a * x0 + y0
    return {
        'title': 'Make one vanish',
        'prompt': f'x + y = {num(s)} and {a}x + y = {num(t)}. What is x?',
        'right': (f'x = {num(x0)}', R(x0)),
        'reason': f'Subtract the first equation from the second: the y\'s cancel and {a - 1}x = {num(t - s)}, so x = {num(x0)}.',
        'wrongs': [
            (f'x = {num(R(t + s, a + 1))}', R(t + s, a + 1), 'added the equations, which doubles y instead of cancelling it.'),
            (f'x = {num(R(s - t, a - 1))}', R(s - t, a - 1), 'subtracted the left sides one way and the right sides the other.'),
            (f'x = {num(t - s)}', R(t - s), f'forgot to divide by {a - 1}.'),
        ],
        'moral': 'Do the same to both sides of both equations.',
        'params': {'a': a, 's': s, 't': t}, 'steps': 2, 'size': 4,
    }


def sys_count(r):
    a, b = r.choice([v for v in range(-6, 7) if v != 0]), r.choice([v for v in range(-6, 7) if v != 0])
    c = r.randint(-9, 9)
    k = r.choice([2, 3, -2])
    kind = r.choice(['none', 'infinite', 'one'])
    if kind == 'one':
        a2, b2 = k * a + r.choice([-1, 1]), k * b
        c2 = r.randint(-9, 9)
    else:
        a2, b2 = k * a, k * b
        c2 = k * c if kind == 'infinite' else k * c + r.choice([-3, -1, 1, 2, 5])
    eq = lambda p, q, rr: f'{poly((p, "x"), (q, "y"))} = {num(rr)}'
    labels = {'none': 'No solution', 'one': 'Exactly one', 'infinite': 'Infinitely many', 'two': 'Exactly two'}
    whys = {
        'none': {'one': 'two lines usually cross once, but these are parallel: the left sides are multiples and the right sides aren\'t.',
                 'infinite': 'the left sides are multiples of each other, but the right sides aren\'t, so the lines are parallel and never meet.',
                 'two': 'two equations don\'t mean two solutions.'},
        'infinite': {'none': 'the equations look different, but one is the other multiplied by a number: they are the same line.',
                     'one': 'two lines usually cross once, but these are the same line.',
                     'two': 'two equations don\'t mean two solutions.'},
        'one': {'none': 'the left sides are not multiples of each other, so the lines aren\'t parallel and must cross.',
                'infinite': 'the equations aren\'t multiples of each other, so they aren\'t the same line.',
                'two': 'two straight lines cross at most once.'},
    }[kind]
    reason = {
        'none': f'Multiply the first equation by {num(k)}: {eq(a2, b2, k * c)}. The second has the same left side but {num(c2)} on the right, so the lines are parallel.',
        'infinite': f'The second equation is the first multiplied by {num(k)}: they describe the same line, and every point on it works.',
        'one': 'The left sides are not multiples of each other, so the two lines have different slopes and cross at exactly one point.',
    }[kind]
    return {
        'title': 'How many solutions?',
        'prompt': f'How many solutions does this system have? {eq(a, b, c)} and {eq(a2, b2, c2)}.',
        'right': (labels[kind], kind),
        'reason': reason,
        'wrongs': [(labels[w], w, whys[w]) for w in whys],
        'moral': 'Two lines meet once, never, or everywhere.',
        'params': {'a': a, 'b': b, 'c': c, 'a2': a2, 'b2': b2, 'c2': c2}, 'steps': 3, 'size': 4,
    }


# ---------------------------------------------------------------- Sunday capstones: several ideas at once

def cap_cancel_trap(r):
    a = r.randint(2, 9)
    s = r.choice([1, -1])
    den = f'x{plus(-s * a)}'
    return {
        'title': 'Too good to be true',
        'prompt': f'For real numbers, solve (x² − {a * a})/({den}) = {num(2 * s * a)}.',
        'right': ('No solution', set()),
        'reason': f'Factor: (x − {a})(x + {a})/({den}) = x{plus(s * a)}, but only for x ≠ {num(s * a)}. Then x{plus(s * a)} = {num(2 * s * a)} gives x = {num(s * a)}, the one value that isn\'t allowed. So there is no solution.',
        'wrongs': [
            (sol({s * a}), {R(s * a)}, f'cancelled the factor and forgot that x = {num(s * a)} makes the bottom zero.'),
            (sol({-s * a}), {R(-s * a)}, f'set the top to zero instead of solving: at x = {num(-s * a)} the left side is 0, not {num(2 * s * a)}.'),
            (sol({2 * s * a}), {R(2 * s * a)}, f'read the left side as just x, dropping the {num(abs(a))}.'),
        ],
        'moral': 'A cancelled factor still forbids its value: check answers against the original.',
        'params': {'a': a, 's': s}, 'steps': 4, 'size': 3,
    }


def cap_ineq_fraction(r):
    a = r.choice([v for v in range(-9, 10) if v != 0])
    k = r.randint(2, 5)
    b = r.choice([v for v in range(-6, 7) if v != 0])
    op = r.choice(list(OPS))
    v = a - k * b
    rl, rs = ray(FLIP[op], v)
    w1 = ray(op, v)
    w2 = ray(FLIP[op], a + k * b)
    w3 = ray(FLIP[op], a - R(b, k))
    return {
        'title': 'Fraction and flip',
        'prompt': f'Solve (x{plus(-a)})/(−{k}) {OPS[op]} {num(b)}.',
        'right': (rl, rs),
        'reason': f'Multiply both sides by −{k}, which turns the inequality around: x{plus(-a)} {OPS[FLIP[op]]} {num(-k * b)}. Then {"add" if a > 0 else "subtract"} {num(abs(a))}: x {OPS[FLIP[op]]} {num(v)}.',
        'wrongs': [
            (w1[0], w1[1], f'multiplied by −{k} without turning the inequality around.'),
            (w2[0], w2[1], f'multiplied {num(b)} by {k} instead of −{k}, losing a sign.'),
            (w3[0], w3[1], f'divided {num(b)} by −{k} instead of multiplying.'),
        ],
        'moral': 'Clear a negative denominator, and the inequality turns around.',
        'params': {'a': a, 'k': k, 'b': b, 'op': op}, 'steps': 4, 'size': 3,
    }


def cap_sum_squares(r):
    x0, y0 = r.sample([v for v in range(-6, 10) if v != 0], 2)
    s, p = x0 + y0, x0 * y0
    return {
        'title': 'Without solving',
        'prompt': f'x + y = {num(s)} and xy = {num(p)}. What is x² + y²?',
        'right': (num(s * s - 2 * p), sp.Integer(s * s - 2 * p)),
        'reason': f'(x + y)² = x² + 2xy + y², so x² + y² = (x + y)² − 2xy = {num(s * s)} − {num(2 * p) if p >= 0 else "(" + num(2 * p) + ")"} = {num(s * s - 2 * p)}.',
        'wrongs': [
            (num(s * s), sp.Integer(s * s), 'took (x + y)² as x² + y², losing the middle term 2xy.'),
            (num(s * s - p), sp.Integer(s * s - p), 'took off the middle term once, xy, instead of 2xy.'),
            (num(s * s + 2 * p), sp.Integer(s * s + 2 * p), 'added the middle term instead of taking it off.'),
        ],
        'moral': 'Know the square of a sum well enough to run it backwards.',
        'params': {'s': s, 'p': p}, 'steps': 4, 'size': 4,
    }


def cap_exp_equation(r):
    g, G = r.choice([(2, 4), (3, 9), (2, 8)])
    e = 2 if G in (4, 9) else 3
    a = r.choice([v for v in range(-5, 6) if v != 0])
    b, c = r.randint(1, 6), r.randint(1, 4)
    x0 = b + e * c - a
    return {
        'title': 'Same base, then solve',
        'prompt': f'Solve {g}^(x{plus(a)}) = {g}{sup(b)} · {G}{sup(c)}.',
        'right': (f'x = {num(x0)}', {R(x0)}),
        'reason': f'Write {G} as {g}{sup(e)}: the right side is {g}{sup(b)} · {g}{sup(e * c)} = {g}{sup(b + e * c)}. Same base, so x{plus(a)} = {b + e * c} and x = {num(x0)}.',
        'wrongs': [
            (f'x = {num(b + c - a)}', {R(b + c - a)}, f'treated {G} as if it were {g}: {G}{sup(c)} is {g}{sup(e * c)}.'),
            (f'x = {num(b + e * c + a)}', {R(b + e * c + a)}, f'moved the {num(abs(a))} with the wrong sign.'),
            (f'x = {num(b * e * c - a)}', {R(b * e * c - a)}, 'multiplied the powers instead of adding them.'),
        ],
        'moral': 'Rewrite with one base, then the powers must match.',
        'params': {'g': g, 'G': G, 'a': a, 'b': b, 'c': c}, 'steps': 4, 'size': 3,
    }


def cap_reciprocal(r):
    # 1/x = 1/b − 1/a = (a − b)/(ab), so with a = b + d, x = b + b²/d: d must divide b².
    b = r.randint(2, 12)
    d = r.choice([v for v in range(1, b * b + 1) if (b * b) % v == 0 and v != b])
    a, x0 = b + d, b + b * b // d
    need(x0 <= 200 and a <= 200, 'too big')
    return {
        'title': 'One over x',
        'prompt': f'Solve 1/x + 1/{a} = 1/{b}.',
        'right': (f'x = {x0}', {R(x0)}),
        'reason': f'1/x = 1/{b} − 1/{a} = {a}/{a * b} − {b}/{a * b} = {num(R(a - b, a * b))}, so x = {x0}. Check: 1/{x0} + 1/{a} = 1/{b}.',
        'wrongs': [
            (f'x = {num(b - a)}', {R(b - a)}, f'flipped each fraction separately, as if 1/x + 1/{a} = 1/{b} meant x + {a} = {b}.'),
            (f'x = {num(R(a * b, b - a))}', {R(a * b, b - a)}, f'subtracted in the wrong order: 1/{a} − 1/{b} instead of 1/{b} − 1/{a}.'),
            (f'x = {num(R(a * b, a + b))}', {R(a * b, a + b)}, f'added 1/{a} instead of subtracting it.'),
        ],
        'moral': 'Combine fractions first; flip only a single fraction.',
        'params': {'a': a, 'b': b}, 'steps': 4, 'size': 3,
    }


# ---------------------------------------------------------------- the catalog

TEMPLATES = {
    # key: (concept, level, make)
    'eq-linear': ('equations', 1, eq_linear),
    'eq-divide-form': ('equations', 1, eq_divide_form),
    'eq-bracket': ('equations', 2, eq_bracket),
    'eq-factor': ('equations', 3, eq_factor),
    'eq-abs': ('equations', 3, eq_abs),
    'ineq-shift': ('inequalities', 1, ineq_shift),
    'ineq-flip': ('inequalities', 2, ineq_flip),
    'ineq-compound': ('inequalities', 2, ineq_compound),
    'ineq-square': ('inequalities', 3, ineq_square),
    'expr-distribute': ('expressions', 1, expr_distribute),
    'expr-collect': ('expressions', 1, expr_collect),
    'expr-square': ('expressions', 2, expr_square),
    'expr-factor': ('expressions', 3, expr_factor),
    'expr-domain': ('expressions', 3, expr_domain),
    'frac-add': ('fractions', 1, frac_add),
    'frac-split': ('fractions', 2, frac_split),
    'frac-solve': ('fractions', 2, frac_solve),
    'frac-terms': ('fractions', 3, frac_terms),
    'rad-sum': ('radicals', 1, rad_sum),
    'rad-principal': ('radicals', 2, rad_principal),
    'rad-extraneous': ('radicals', 3, rad_extraneous),
    'rad-simplify': ('radicals', 3, rad_simplify),
    'exp-product': ('exponents', 1, exp_product),
    'exp-negative': ('exponents', 1, exp_negative),
    'exp-sum-square': ('exponents', 1, exp_sum_square),
    'exp-power-power': ('exponents', 2, exp_power_power),
    'exp-fraction': ('exponents', 3, exp_fraction),
    'sys-sum-diff': ('systems', 2, sys_sum_diff),
    'sys-eliminate': ('systems', 2, sys_eliminate),
    'sys-count': ('systems', 3, sys_count),
    # Sunday capstones mix several ideas; in Unlimited they are filed as "mixed", level 3.
    'cap-cancel-trap': ('mixed', 4, cap_cancel_trap),
    'cap-ineq-fraction': ('mixed', 4, cap_ineq_fraction),
    'cap-sum-squares': ('mixed', 4, cap_sum_squares),
    'cap-exp-equation': ('mixed', 4, cap_exp_equation),
    'cap-reciprocal': ('mixed', 4, cap_reciprocal),
}
