#!/usr/bin/env python3
"""Deterministic strict scorer for the 34-task baseline. Input: JSON list of 34 answer strings.
Supplements check_regex; semantic quality remains a separate judgement. No code execution."""
import ast, json, re, sys

def lines(a): return [l.strip() for l in a.strip().splitlines() if l.strip()]
def code_ok(a, needle):
    try: ast.parse(a)
    except SyntaxError: return False
    return needle in a
def translation_ok(a):
    return (len(re.findall(r'user\d+ — 01\.01\.2026 10:\d\d', a)) == 12
        and all(f'https://example.org/{i}' in a for i in range(12))
        and a.count('@Wiki Admin') == 12 and a.lower().count('nicht') >= 12
        and 'wiki page' not in a.lower())
def points_ok(a, *words):
    return len(re.findall(r'(?m)^\s*(?:\d+[.)]|[-*])\s', a)) >= 3 and all(w.lower() in a.lower() for w in words)

CHECKS = {
 1: lambda a: a.strip() == '42',
 2: lambda a: a.strip() == 'test',
 3: lambda a: code_ok(a, 'def add'),
 4: lambda a: a.strip() == '[0, 1, 4, 9]',
 5: lambda a: a.strip() == 'Nein',
 6: lambda a: a.strip() == '150',
 7: lambda a: 'Ministerium' in a and 'Eisenbahnplan' in a,
 8: lambda a: 'Kinder' in a and 'nicht' in a,
 9: lambda a: all(w in a for w in ('Ausschuss','Kosten','Finanzierung')),
 10: lambda a: a.strip() == 'OK',
 11: lambda a: a.strip() == 'Clara',
 12: lambda a: json.loads(a) == {"name":"test","count":3},
 13: translation_ok, 14: translation_ok, 19: translation_ok, 20: translation_ok,
 15: lambda a: code_ok(a,'def merge_intervals') and 'assert' in a,
 16: lambda a: points_ok(a,'Ursache','Folge','Gegenmaßnahme'),
 17: lambda a: 'MARKER_MITTE_4711' in a,
 18: lambda a: lines(a) == ['FEHLER' if i%3==0 else 'OK' for i in range(20)],
 21: lambda a: code_ok(a,'def binary_search') and 'assert' in a,
 22: lambda a: code_ok(a,'class LRUCache') and 'def get' in a and 'def put' in a,
 23: lambda a: points_ok(a,'Ursache','Folge','Gegenmaßnahme'),
 24: lambda a: points_ok(a,'Ursache','Folge','Gegenmaßnahme'),
 25: lambda a: 'MARKER_MITTE_8822' in a,
 26: lambda a: lines(a) == ['FEHLER' if i%4==0 else 'OK' for i in range(30)],
 27: lambda a: lines(a) == [f'key{i}=Das Ministerium genehmigt Plan {i} nicht.' for i in range(20)] or (
        len(lines(a))==20 and all(l.startswith(f'key{i}=') and 'nicht' in l for i,l in enumerate(lines(a)))),
 28: lambda a: code_ok(a,'def parse_csv') and 'return' in a and 'import csv' not in a,
 29: lambda a: ('Nein' in a or 'nicht' in a) and all(w in a for w in ('X','Y','Z')),
 30: lambda a: points_ok(a,'Kosten','Finanzierung'),
 31: lambda a: a.strip() == str(list(range(0,204,7))),
 32: lambda a: all(t in a for t in ('§RRed§!','$COUNT$','[GetName]','nicht')),
 33: lambda a: code_ok(a,'def flatten') and 'assert' in a,
 34: lambda a: points_ok(a,'Charge','Output','Eskalation'),
}
def score(answers):
    assert len(answers) == 34, f'expected 34 answers, got {len(answers)}'
    out = {}
    for i, a in enumerate(answers, 1):
        try: out[i] = bool(CHECKS[i](a))
        except Exception: out[i] = False
    return out
if __name__ == '__main__':
    ans = json.load(open(sys.argv[1]))
    r = score(ans)
    print(json.dumps({'passed': sum(r.values()), 'total': 34,
          'failed': [i for i,v in r.items() if not v]}, ensure_ascii=False))
