#!/usr/bin/env python3
"""The BalanceFables checker: python3 -E tools/check.py < jobs.json > puzzles.json

Nothing in a puzzle is trusted until it is checked here. For every draw from tools/templates.py:

1. The right answer is worked out again, independently, with sympy: equations and inequalities
   are solved by sympy's solvers over the real numbers, expansions and factorings are expanded and
   compared, and simplifications are simplified. The template's own answer must match it.
2. Each wrong choice must be wrong: its value differs from the right one.
3. No two choices may be equal, in words or in value.

A draw that fails any check is thrown away and drawn again with the next seed. The counts of
rejected draws, by reason, come back with the puzzles.

Input:  {"seed": "...", "slots": [{"template": "eq-linear", "label": "w0-1"}, ...]}
Output: {"puzzles": [...], "rejected": {"eq-linear": {"reason": count}}}
Slots are made in order, and no two puzzles anywhere in one run may be alike.
"""
import itertools
import json
import os
import random
import sys

import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import templates as T  # noqa: E402

ATTEMPTS = 200
X = sp.Symbol('x', real=True)
Y = sp.Symbol('y', real=True)
REALS = sp.S.Reals


# ---------------------------------------------------------------- comparisons (as in the Math Fables drafts)

def same(a, b):
    """Two answers are equal: sympy expressions, sets, intervals, tuples, numbers or plain text."""
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(same(p, q) for p, q in zip(a, b))
    if isinstance(a, (set, frozenset)) or isinstance(b, (set, frozenset)):
        if not (isinstance(a, (set, frozenset)) and isinstance(b, (set, frozenset))):
            return False
        return set(map(sp.nsimplify, a)) == set(map(sp.nsimplify, b))
    if isinstance(a, str) or isinstance(b, str):
        return a == b
    if isinstance(a, sp.Set) or isinstance(b, sp.Set):
        return isinstance(a, sp.Set) and isinstance(b, sp.Set) and a == b
    if isinstance(a, (list, tuple)) or isinstance(b, (list, tuple)):
        return False
    return sp.simplify(sp.sympify(a) - sp.sympify(b)) == 0


def solutions(expr_or_eq):
    """The real solutions of an equation, as a Python set (sympy's solveset over the reals)."""
    s = sp.solveset(expr_or_eq, X, REALS)
    if s == sp.EmptySet:
        return set()
    if not isinstance(s, sp.FiniteSet):
        raise ValueError(f'expected finitely many solutions, got {s}')
    return set(s)


def solve_ineq(lhs, op, rhs):
    return sp.solve_univariate_inequality({'<': lhs < rhs, '<=': lhs <= rhs, '>': lhs > rhs, '>=': lhs >= rhs}[op], X, relational=False)


# ---------------------------------------------------------------- independent answers

def truth(key, p):
    Q = sp.Rational
    if key == 'eq-linear':
        return solutions(sp.Eq(p['a'] * X + p['b'], p['c']))
    if key == 'eq-divide-form':
        return solutions(sp.Eq(X / p['a'] + p['b'], p['c']))
    if key == 'eq-bracket':
        return solutions(sp.Eq(p['a'] * (X + p['b']), p['c']))
    if key == 'eq-factor':
        return solutions(sp.Eq(p['m'] * X ** 2, p['m'] * p['k'] * X))
    if key == 'eq-abs':
        return solutions(sp.Eq(sp.Abs(X - p['a']), p['b']))
    if key == 'ineq-shift':
        return solve_ineq(X + p['a'], p['op'], p['b'])
    if key == 'ineq-flip':
        return solve_ineq(-p['a'] * X, p['op'], p['b'])
    if key == 'ineq-compound':
        return sp.Intersection(solve_ineq(p['a'] * X + p['b'], '>', p['c']), solve_ineq(p['a'] * X + p['b'], '<', p['d']))
    if key == 'ineq-square':
        return solve_ineq(X ** 2, p['op'], p['k'] ** 2)
    if key == 'expr-distribute':
        return sp.expand(p['k'] * (X + p['m']))
    if key == 'expr-collect':
        return sp.expand(p['a'] * X + p['b'] + p['c'] * X - p['d'])
    if key == 'expr-square':
        return sp.expand((p['c'] * X + p['a']) ** 2)
    if key == 'expr-factor':
        f = sp.factor(X ** 2 + (p['p'] + p['q']) * X + p['p'] * p['q'])
        return f
    if key == 'expr-domain':
        a, s = p['a'], p['s']
        num, den = X ** 2 - a * a, X - s * a
        return (sp.cancel(num / den), frozenset(sp.solveset(den, X, REALS)))
    if key == 'frac-add':
        return Q(p['a'], p['b']) + Q(p['c'], p['d'])
    if key == 'frac-split':
        return sp.expand((X + p['k'] * p['d']) / p['d'])
    if key == 'frac-solve':
        return solutions(sp.Eq(X / p['a'] + X / p['b'], p['c']))
    if key == 'frac-terms':
        e = (X + p['a']) / (X + p['b'])
        assert sp.cancel(e) == e or sp.simplify(sp.cancel(e) - e) == 0
        return e
    if key == 'rad-sum':
        return sp.sqrt(p['m']) + sp.sqrt(p['n'])
    if key == 'rad-principal':
        return sp.sqrt((-p['k']) ** 2)
    if key == 'rad-extraneous':
        # Solve √(x + p) = x + q over the reals: sympy's solveset checks the roots itself.
        return solutions(sp.Eq(sp.sqrt(X + p['p']), X + p['q']))
    if key == 'rad-simplify':
        return sp.sqrt(p['n'])
    if key == 'exp-product':
        B = X if p['base'] == 'x' else sp.Integer(p['base'])
        return sp.powsimp(B ** p['a'] * B ** p['b'])
    if key == 'exp-negative':
        return sp.Integer(p['a']) ** (-p['n'])
    if key == 'exp-sum-square':
        return sp.Integer(p['m'] + p['n']) ** 2
    if key == 'exp-power-power':
        return sp.powdenest((X ** p['a']) ** p['b'], force=True)
    if key == 'exp-fraction':
        return sp.Integer(p['base']) ** sp.Rational(p['m'], p['n'])
    if key == 'sys-sum-diff':
        sol = sp.solve([sp.Eq(X + Y, p['s']), sp.Eq(X - Y, p['d'])], [X, Y], dict=True)[0]
        return sol[X] if p['ask'] == 'x' else sol[Y]
    if key == 'sys-eliminate':
        sol = sp.solve([sp.Eq(X + Y, p['s']), sp.Eq(p['a'] * X + Y, p['t'])], [X, Y], dict=True)[0]
        return sol[X]
    if key == 'sys-count':
        s = sp.linsolve([p['a'] * X + p['b'] * Y - p['c'], p['a2'] * X + p['b2'] * Y - p['c2']], [X, Y])
        if s == sp.EmptySet:
            return 'none'
        (pt,) = list(s)
        return 'infinite' if any(v.free_symbols for v in pt) else 'one'
    if key == 'cap-cancel-trap':
        a, s = p['a'], p['s']
        return solutions(sp.Eq((X ** 2 - a * a) / (X - s * a), 2 * s * a))
    if key == 'cap-ineq-fraction':
        return solve_ineq((X - p['a']) / (-p['k']), p['op'], p['b'])
    if key == 'cap-sum-squares':
        sols = sp.solve([sp.Eq(X + Y, p['s']), sp.Eq(X * Y, p['p'])], [X, Y], dict=True)
        vals = {sp.simplify(d[X] ** 2 + d[Y] ** 2) for d in sols}
        assert len(vals) == 1
        return vals.pop()
    if key == 'cap-exp-equation':
        return solutions(sp.Eq(sp.Integer(p['g']) ** (X + p['a']), sp.Integer(p['g']) ** p['b'] * sp.Integer(p['G']) ** p['c']))
    if key == 'cap-reciprocal':
        return solutions(sp.Eq(1 / X + sp.Rational(1, p['a']), sp.Rational(1, p['b'])))
    raise KeyError(f'no independent check for {key}')


def problems(key, d):
    """Every reason this draw can't be used, or none."""
    out = []
    t = truth(key, d['params'])
    label, value = d['right']
    if not same(value, t):
        out.append('right answer disagrees with sympy')
    if len(d['wrongs']) != 3:
        out.append('needs three wrong choices')
    for wl, wv, why in d['wrongs']:
        if same(wv, t):
            out.append('a wrong choice is actually right')
        if not why:
            out.append('a wrong choice names no mistake')
    labels = [label] + [w[0] for w in d['wrongs']]
    if len(set(labels)) != 4:
        out.append('two choices read the same')
    values = [value] + [w[1] for w in d['wrongs']]
    for i, j in itertools.combinations(range(4), 2):
        if same(values[i], values[j]):
            out.append('two choices are equal')
    return sorted(set(out))


# ---------------------------------------------------------------- making puzzles

def make(seed, slot, seen, rejected):
    key = slot['template']
    concept, level, maker = T.TEMPLATES[key]
    for attempt in range(ATTEMPTS):
        r = random.Random(f'{seed}:{slot["label"]}:{attempt}')
        try:
            d = maker(r)
        except T.Skip as e:
            reason = f'no clear puzzle ({e})'
        else:
            bad = problems(key, d)
            if not bad:
                order = r.sample(range(4), 4)
                options = [d['right']] + [(wl, wv) for wl, wv, _ in d['wrongs']]
                choices = [options[i][0] for i in order]
                fingerprint = json.dumps([d['prompt'], sorted(choices)])
                if fingerprint not in seen:
                    seen.add(fingerprint)
                    why = {wl: m for wl, _, m in d['wrongs']}
                    # A choice that has its own colon is quoted, so its mistake still reads clearly.
                    notes = ' '.join(f'{"“" + c + "”" if ":" in c else c}: {why[c]}' for c in choices if c != d['right'][0])
                    return {
                        'template': key, 'concept': concept, 'level': level,
                        'title': d['title'], 'prompt': d['prompt'], 'choices': choices, 'answer': choices.index(d['right'][0]),
                        'explanation': f'{d["reason"]} {notes}', 'moral': d['moral'],
                        'steps': d['steps'], 'size': d['size'], 'seed': f'{seed}:{slot["label"]}:{attempt}',
                    }
                reason = 'the same as an earlier puzzle'
            else:
                reason = '; '.join(bad)
        rejected.setdefault(key, {})
        rejected[key][reason] = rejected[key].get(reason, 0) + 1
    raise SystemExit(f'{key} ({slot["label"]}): no puzzle passed the checks in {ATTEMPTS} draws: {rejected.get(key)}')


def main():
    req = json.load(sys.stdin)
    seen, rejected = set(), {}
    puzzles = [make(req['seed'], s, seen, rejected) for s in req['slots']]
    json.dump({'puzzles': puzzles, 'rejected': rejected}, sys.stdout, ensure_ascii=False)


if __name__ == '__main__':
    main()
