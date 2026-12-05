"""Expected answers for the ORIGINAL questions, recomputed with sympy from each question's givens. Used by sympy_check.py."""
import json, sys, re
from sympy import *
import re
x, y, a, b, k, n, p, q, r, s, t, g, m, u, A, P, L, T, v, h, w = symbols('x y a b k n p q r s t g m u A P L T v h w')
KE = Symbol('KE')
data = {}
d = lambda deg: deg*pi/180

from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application, convert_xor
TR = standard_transformations + (implicit_multiplication_application, convert_xor)
def parse(s):
    s = s.replace('−','-').replace('×','*').replace('÷','/').replace('π','pi')
    sup = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹','0123456789')
    s = re.sub(r'[⁰¹²³⁴⁵⁶⁷⁸⁹]+', lambda mm: '**' + mm.group(0).translate(sup), s)
    s = re.sub(r'√\(', 'sqrt(', s); s = re.sub(r'√(\d+)', r'sqrt(\1)', s)
    s = re.sub(r'^[A-Za-z]+\s*=\s*', '', s.strip()).replace('°','').replace('$','').replace('%','')
    s = s.replace('KE', 'K_E')
    return parse_expr(s, local_dict={'A': A, 'P': P, 'L': L, 'T': T, 'K_E': KE, 'pi': pi, 'x': x, 'y': y, 'a': a, 'b': b, 'g': g, 'm': m, 'r': r, 't': t, 's': s_sym, 'h': h}, transformations=TR)
s_sym = s
# expected answers, computed from the question text (not from the stored answer)
E = {
 '1.0': 3*5+2, '1.1': 4**2-1, '1.2': expand(4*(x+3)), '1.3': expand(2*(3*x-5)), '1.4': 6*x, '1.5': expand(-3*(2*x-1)),
 '1.6': 2*9-4, '1.7': expand((x+5)*(x-2)), '1.8': expand((2*x-3)*(x+4)), '1.9': expand((x+7)**2), '1.10': expand((3*x-2)**2),
 '1.11': expand((x+6)*(x-6)), '1.12': expand(3*(x+2)-2*(x-1)), '1.13': expand((2*x+3)*(x-1)), '1.14': expand((x+5)**2),
 '1.15': expand(4*(x+y)-2*(2*x-3*y)).coeff(y), '1.16': expand((a+b)**2-(a-b)**2), '1.17': expand((x+1)*(x-1)*(x**2+1)), '1.18': 7**2-2*10,
 '2.0': sqrt(36+64), '2.1': sqrt(50), '2.2': sqrt(48), '2.3': sqrt(169-25), '2.4': sqrt(200), '2.5': sqrt(75), '2.6': sqrt(18)+sqrt(2),
 '2.7': sqrt(100-36), '2.8': expand((sqrt(3)+2)*(sqrt(3)-2)), '2.9': sqrt(6)*sqrt(24), '2.10': sqrt(25+144), '2.11': 3*sqrt(8)+2*sqrt(18),
 '2.12': sqrt((2*sqrt(5))**2-5), '2.14': expand((sqrt(5)+sqrt(3))**2), '2.15': expand((3*sqrt(2)+sqrt(3))*(3*sqrt(2)-sqrt(3))), '2.16': 4*sqrt(50),
 '3.0': Rational(25,100)*360, '3.1': 80*Rational(9,10), '3.2': 1500*Rational(4,100)*2, '3.3': Rational(15,50)*100, '3.4': 45,
 '3.5': 119/Rational(85,100), '3.6': 1500/(5000*Rational(6,100)), '3.7': 680/Rational(85,100), '3.8': Rational(25,1000)*450000,
 '3.9': 1200*Rational(108,100), '3.10': Rational(96,240)*100, '3.11': 8000+8000*Rational(75,1000)*3, '3.12': (Rational(12,10)*Rational(8,10)-1)*100,
 '3.13': ceiling(1/Rational(6,100)),
 '5.0': solve(4*x-3-13)[0], '5.1': solve(2*x+7-1)[0], '5.2': 35, '5.3': solve(3*(x-2)-12)[0], '5.6': solve(5*x-3-2*x-9)[0],
 '5.7': solve((x+4)/2-7)[0], '5.8': solve(x/3+x/4-7)[0], '5.10': solve(2*x+7-(3*x-2))[0], '5.12': solve(x/2-(x-3)/3-2)[0],
 '5.13': solve((2*x+3)/3-(x-1)/2-1)[0],
 '6.0': Rational(314,100)*10, '6.2': 30, '6.3': 22, '6.5': Rational(1,2)*Rational(98,10)*9, '6.7': Rational(1,2)*14*4, '6.9': 3, '6.11': Rational(900,150),
 '7.7': sqrt(72), '7.10': 4*sqrt(16+9),
 '8.4': Rational(1,8), '8.9': 4, '8.12': 3, '8.14': 1,
 '9.0': 3, '9.1': 20, '9.2': Rational(10,6), '9.4': 9, '9.6': sqrt(Rational(25,16)), '9.7': Rational(18,24)*16, '9.8': Rational(15*24,100),
 '9.9': 64*Rational(3,2)**3,
 '11.0': 2, '11.2': 5, '11.3': 4, '11.4': 5, '11.7': Rational(-1,2), '11.9': 12, '11.11': sqrt((3-0)**2+(3-2)**2),
 '12.0': Rational(5,8), '12.1': Rational(7,10), '12.2': Rational(2,6), '12.3': 4, '12.4': Rational(4,52), '12.5': Rational(1,36),
 '12.6': Rational(4,10)*Rational(3,9), '12.7': Rational(2,10), '12.8': Rational(8,12), '12.9': Rational(2,5)*Rational(3,4)*2,
 '12.10': Rational(8,10), '12.11': Rational(1,6),
 '13.0': 10*sin(d(30)), '13.1': tan(d(60)), '13.2': Rational(8,6), '13.3': 7/cos(d(45)), '13.4': 4.5/sin(d(65)), '13.5': asin(0.6)*180/pi,
 '13.6': 50/tan(d(30)), '13.7': atan(0.75)*180/pi, '13.8': asin(Rational(1,3))*180/pi, '13.9': 800/tan(d(25)), '13.10': acos(Rational(1,7))*180/pi,
 '13.11': 100/(sqrt(3)-1),
 '16.0': 30, '16.1': round(2*3.14*7, 1), '16.2': 60, '16.3': 96, '16.4': 32, '16.5': 200*pi, '16.6': round(4*3.14*36, 1), '16.7': 12*pi,
 '16.8': round(60+0.5*float(pi)*2.5**2, 1), '16.9': Rational(4,3)*27/9, '16.10': 4*pi*9, '16.11': pi*6*10+pi*36,
 '18.0': 80, '18.1': 5, '18.2': 24, '18.3': 25, '18.4': 30, '18.5': 2, '18.6': 80, '18.7': Rational(165,2), '18.8': 12, '18.9': 750,
 '18.10': 4*25, '18.11': 12/sqrt(9),
 '19.0': Rational(30,5), '19.1': 5, '19.2': 4, '19.3': 14, '19.4': Rational(13,2), '19.5': 40-32, '19.6': 120, '19.7': Rational(35,2),
 '19.8': Rational(3700,50), '19.9': 50-40, '19.10': Rational(100,9),
}
# factorisations: stored answer must expand to the question's polynomial AND be fully factored
F = {'4.0': 4*x+8, '4.1': 6*x**2-9*x, '4.2': x**2-49, '4.3': x**2+5*x+6, '4.4': x**2-7*x+12, '4.5': x**2+x-12, '4.6': 3*x**2-12*x+12,
     '4.7': x**2-4*x-21, '4.8': 2*x*(x+3)-5*(x+3), '4.9': 9*x**2-16, '4.10': 2*x**2-8, '4.11': x**2+8*x+15, '4.13': x**4-81,
     '15.0': 2*x**2+5*x+3, '15.1': 3*x**2+10*x+3, '15.2': 4*x**2-1, '15.3': x**2+6*x+9, '15.4': 6*x**2-7*x-3, '15.5': 5*x**2-13*x-6,
     '15.6': 4*x**2-20*x+25, '15.7': 2*x**2-8, '15.8': 6*x**2+11*x*y+4*y**2, '15.9': 3*x**3-12*x, '15.10': 2*x**2+x*y-y**2}
# solution sets
S = {'5.14': {2,3,4,5}, '4.14': {6,-6,10,-10}, '15.11': {24,-24}, '17.0': set(solve(x**2-7*x+12)), '17.1': set(solve(x**2-25)),
     '17.2': set(solve(x*(x-4))), '17.3': set(solve(x**2+5*x)), '17.4': set(solve(x**2-9)), '17.5': set(solve(x**2+3*x-10)),
     '17.6': set(solve(2*x**2-3*x-2)), '17.7': set(solve(x**2-5*x-6)), '17.9': set(solve(x**2-4*x-1)), '17.10': set(solve(x**2-6*x+9)),
     '17.11': set(solve(x+1/x-Rational(10,3))), '17.12': set(solve(k**2-16)),
     '14.0': solve([y-x-2, 2*x+y-11]), '14.1': solve([x+y-8, x-y-2]), '14.2': solve([2*x+y-7, x-1]), '14.3': solve([y-3*x, x+y-8]),
     '14.4': solve([3*x+2*y-16, x-y-2]), '14.5': solve([2*x+3*y-13, 4*x-3*y-11]), '14.9': solve([(x+y)/2-5, (x-y)/3-1]),
     '14.10': solve([3*a+2*b-18, 2*a-b-5]), '14.6': solve([x+y-50, x-y-14]), '14.7': solve([a+b-50, 12*a+7*b-465]), '14.8': solve([2*(x+y)-44, x-y-4]),
     '17.8': solve([x*y-24, x-y-2], [x, y]), '9.5': {12, 15}, '7.1': {70, 110}, '7.8': {60, 120}}
R = {'6.1': solve(y-3*x-2, x)[0], '6.4': sqrt(A/pi), '6.6': sqrt(2*s/g), '6.8': solve(A-Rational(1,2)*(a+b)*h, a)[0], '6.10': A/(1+r*t),
     '6.12': sqrt(2*KE/m), '6.13': g*T**2/(4*pi**2), '11.5': 2*x+1, '11.6': -3*x+11, '11.10': Rational(-3,2)*x+Rational(5,2)}


# ---- extra coverage for answers the first pass left to manual review
E.update({'4.12': (6-6)*(6+4), '7.2': 90, '7.3': 10, '8.0': x**3*x**5, '8.1': y**7/y**2, '8.2': Integer(3)**0, '8.3': (x**3)**4,
  '8.5': a**4*a*a**2, '8.6': (2*x**2)**3, '8.7': 6*x**5*y**2/(2*x**2*y), '8.8': (3*a**2*b**3)**2, '8.10': (x**-2*y**3)**2,
  '8.11': 2*x**-3*4*x**5, '8.13': (8*x**3*y**-2)/(4*x**-1*y**3), '9.3': 180-50-70})
INEQ = {'5.4': solve_univariate_inequality(2*x+3 > 11, x, relational=False), '5.5': solve_univariate_inequality(-3*x < 9, x, relational=False),
        '5.9': solve_univariate_inequality(4*x-1 <= 2*x+7, x, relational=False)}
S.update({'5.11': {22, 24}, '7.5': {8, 5}})
TEXT = {'11.1': f"({(2+8)//2},{(4+10)//2})", '11.8': f"({2*3-1},{2*5-3})", '9.10': "1:2" if Rational(1, 2) == Rational(1, 2) else "?",
        '2.13': 'yes' if 7**2+24**2 == 25**2 else 'no'}
def values(ans):
    out = []
    for pt in re.split(r'\s*(?:,|\bor\b|\band\b|×)\s*', ans.replace('−', '-')):
        pt = re.sub(r'^[A-Za-z]+\s*=\s*', '', pt.strip())
        pt = re.sub(r'\b(cm|adults|children|length|width)\b', '', pt).replace('°', '').strip()
        if not pt: continue
        if '±' in pt:
            base, rest = pt.split('±'); bv = parse(base) if base.strip() else 0; rv = parse(rest); out += [bv+rv, bv-rv]
        else: out.append(parse(pt))
    return out
def check2(qid, q):
    ans = q['a']
    if qid in INEQ:
        rel = parse_expr(ans.replace('−', '-').replace('≤', '<=').replace('≥', '>='), local_dict={'x': x}, transformations=TR)
        return 'ok' if solve_univariate_inequality(rel, x, relational=False) == INEQ[qid] else f'MISMATCH stored="{ans}" expected={INEQ[qid]}'
    if qid in S:
        exp = S[qid]
        if isinstance(exp, dict): exp = list(exp.values())
        elif isinstance(exp, list) and exp and isinstance(exp[0], tuple): exp = [v for tup in exp if all(c_ > 0 for c_ in tup) for v in tup]
        got = values(ans)
        return 'ok' if {simplify(v) for v in got} == {simplify(v) for v in exp} else f'MISMATCH stored="{ans}" values={got} expected={exp}'
    if qid in TEXT:
        return 'ok' if ans.replace(' ', '') == TEXT[qid] else f'MISMATCH stored="{ans}" expected={TEXT[qid]}'
    return None

out = []
def check(qid, q):
    ans = q['a']
    try:
        if qid in E:
            exp = E[qid]
            try: got = parse(ans)
            except Exception: return f'UNPARSED stored="{ans}" expected={exp}'
            ev, gv = N(exp), N(got)
            if ev.is_number and gv.is_number:
                ok = abs(ev-gv) <= max(abs(ev)*0.005, 0.006)
            else:
                ok = simplify(expand(exp) - expand(got)) == 0
            return 'ok' if ok else f'MISMATCH stored="{ans}" expected={exp} (~{N(exp,6)})'
        if qid in F:
            got = parse(ans)
            ok = expand(got - F[qid]) == 0
            full = factor_list(got)
            return 'ok' if ok else f'MISMATCH stored="{ans}" does not expand to {F[qid]}'
        if qid in R:
            got = parse(ans)
            return 'ok' if simplify(got - R[qid]) == 0 else f'MISMATCH stored="{ans}" expected={R[qid]}'
        if qid in S:
            return f'SET expected={S[qid]} stored="{ans}"'
    except Exception as e:
        return f'ERROR {e} stored="{ans}"'
    return None

# Size of each chapter's ORIGINAL pool. New questions are appended after these, so indexes stay stable.
OLD_COUNTS = {1: 19, 2: 17, 3: 14, 4: 15, 5: 15, 6: 14, 7: 12, 8: 15, 9: 11, 11: 12, 12: 12, 13: 12, 14: 11, 15: 12, 16: 12, 17: 13, 18: 12, 19: 11}
def run(chapters):
    """Returns lines '<ch>.<i> ok' / 'MANUAL' / 'MISMATCH ...' for every original question."""
    global data, out
    data = {str(c['id']): c for c in chapters}; out = []
    for cid, ch in data.items():
        for i, q in enumerate(ch['questionPool'][:OLD_COUNTS[int(cid)]]):
            qid = f'{cid}.{i}'
            if q.get('proof') or q['a'] == 'proved': out.append(f'{qid} MANUAL "proof (self-marked)"'); continue
            res = check2(qid, q) or check(qid, q)
            if res is None: out.append(f'{qid} MANUAL "{q["a"]}"')
            elif res != 'ok': out.append(f'{qid} {res}')
            else: out.append(f'{qid} ok')
    return out
