from pathlib import Path
import csv
import json

root = Path(__file__).resolve().parent
def table(name):
    with (root / name).open(encoding='utf8') as f:
        return list(csv.DictReader(f))

audit = json.loads((root/'audit.json').read_text())
segments = table('segments.csv')
assert sum(int(r['n']) for r in segments) == audit['test'] == 18603
assert sum(int(r['late']) for r in segments) == audit['late'] == 672
rows = table('capacity.csv')
for cap in (5, 10, 20, 30):
    group = [r for r in rows if int(r['cap']) == cap]
    assert len(group) == 3 and len(set(r['review'] for r in group)) == 1
    hits = {r['model']:int(r['hits']) for r in group}
    assert hits['Logistic'] == sum(int(r['hit'+str(cap)]) for r in segments)
    if cap == 10:
        assert int(group[0]['review']) == 1857
        assert hits == {'Logistic':124,'Forest':88,'Shortest':154}
assert len(table('metrics.csv')) == 3
print('PASS: order counts, equal budgets, segment totals and headline results')
